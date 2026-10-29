"""
Full depth benchmark runner - one model per call:  python run_depth.py MODEL_NAME   (or --list)
Reads ROOT/frames.csv (written by Cell 1). For every frame it saves, per model:
  preds/MODEL/KEY.npz : pz  = raw model output at the LiDAR pixels
                        obj = raw model output, median over the central half of each YOLO box
  dense/MODEL/KEY.npy : full depth map (float16, longest side 640) - only for keys in dense_keys.txt
Resumable at frame level. Every model gets the RGB image only.
"""
import argparse, json, os, subprocess, sys, time, traceback
from pathlib import Path
import numpy as np, pandas as pd, cv2

ROOT = Path(os.environ.get("DEPTH_ROOT", os.environ.get("DEPTH_SMOKE_ROOT", r"D:\Depth_Full")))
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")   # less GPU memory fragmentation
RUN_NOTES = {}   # anything a loader changed from its defaults (e.g. smaller input size) - saved in _status.json
DEV = "cuda"

# ---------------------------------------------------------------- helpers
def to_hw(d, H, W):
    import torch, torch.nn.functional as F
    if not torch.is_tensor(d): d = torch.from_numpy(np.ascontiguousarray(np.asarray(d, np.float32)))
    d = d.detach().float().squeeze()
    while d.dim() > 2: d = d[0]
    d = d[None, None]
    if tuple(d.shape[-2:]) != (H, W):
        d = F.interpolate(d, size=(H, W), mode="bilinear", align_corners=False)
    return d[0, 0].cpu().numpy()

def chw_uint8(rgb):
    import torch
    return torch.from_numpy(rgb).permute(2, 0, 1).to(DEV)

def chw_float(rgb):
    import torch
    return torch.tensor(rgb / 255.0, dtype=torch.float32, device=DEV).permute(2, 0, 1)

# ---------------------------------------------------------------- loaders
def hf_checkpoint(repo, filename=None):
    # download a checkpoint from a Hugging Face repo; if no filename given, find the single .pt/.pth/.ckpt file
    from huggingface_hub import hf_hub_download, list_repo_files
    if filename:
        try: return hf_hub_download(repo, filename)
        except Exception as e:
            raise RuntimeError(f"{repo}: could not download '{filename}' ({type(e).__name__}). Files in repo: {list_repo_files(repo)}")
    files = list_repo_files(repo)
    cands = [f for f in files if f.endswith((".pt", ".pth", ".ckpt"))]
    if len(cands) != 1:
        raise RuntimeError(f"{repo}: need exactly one checkpoint file, found {cands}. All files: {files}")
    return hf_hub_download(repo, cands[0])

def ensure_repo(url, env_var, default_dir):
    # clone a GitHub repo once (resumable) and put it first on the import path
    path = os.environ.get(env_var, default_dir)
    if not os.path.exists(os.path.join(path, ".git")):
        subprocess.run(["git", "clone", "--depth", "1", url, path], check=True)
    sys.path.insert(0, path)
    return Path(path)

def load_strict(load_fn):
    # fail loudly if the checkpoint does not fit the model (otherwise missing weights stay random = garbage depth)
    import warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        m = load_fn()
    bad = [str(x.message) for x in w if "absent from the checkpoint" in str(x.message) or "have no counterpart" in str(x.message)]
    if bad: raise RuntimeError("checkpoint does not match the model: " + bad[0][:300])
    return m

# each loader returns predict(rgb uint8 HxWx3, image_path, K) -> HxW raw output. K is ignored by every model.
def hf(name, post="none", fp16=True):
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    proc = AutoImageProcessor.from_pretrained(name)
    model = AutoModelForDepthEstimation.from_pretrained(name).to(DEV).eval()
    def predict(rgb, path, K):
        H, W = rgb.shape[:2]
        inp = proc(images=Image.fromarray(rgb), return_tensors="pt").to(DEV)
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16, enabled=fp16):
            out = model(**inp)
        for k in ("predicted_depth", "field_of_view", "focal_length"):
            if getattr(out, k, None) is not None: setattr(out, k, getattr(out, k).float())
        if post == "target":   d = proc.post_process_depth_estimation(out, target_sizes=[(H, W)])[0]["predicted_depth"]
        elif post == "source": d = proc.post_process_depth_estimation(out, source_sizes=[(H, W)])[0]["predicted_depth"]
        else:                  d = out.predicted_depth
        return to_hw(d, H, W)
    return predict

def marigold(name):
    import torch
    from PIL import Image
    from diffusers import MarigoldDepthPipeline
    try: pipe = MarigoldDepthPipeline.from_pretrained(name, variant="fp16", torch_dtype=torch.float16)
    except Exception: pipe = MarigoldDepthPipeline.from_pretrained(name, torch_dtype=torch.float16)
    pipe = pipe.to(DEV); pipe.set_progress_bar_config(disable=True)
    def predict(rgb, path, K):
        H, W = rgb.shape[:2]
        out = pipe(Image.fromarray(rgb), generator=torch.Generator(DEV).manual_seed(0))
        return to_hw(np.asarray(out.prediction, np.float32), H, W)
    return predict

def unidepth(version):
    import torch
    from unidepth.models import UniDepthV1, UniDepthV2
    cls, repo = (UniDepthV1, "lpiccinelli/unidepth-v1-vitl14") if version == 1 else (UniDepthV2, "lpiccinelli/unidepth-v2-vitl14")
    m = cls.from_pretrained(repo).to(DEV).eval()
    def predict(rgb, path, K):
        with torch.no_grad(): p = m.infer(chw_uint8(rgb))
        return to_hw(p["depth"], *rgb.shape[:2])
    return predict

def unik3d():
    import torch
    from unik3d.models import UniK3D
    m = UniK3D.from_pretrained("lpiccinelli/unik3d-vitl").to(DEV).eval()
    def predict(rgb, path, K):
        with torch.no_grad(): p = m.infer(chw_uint8(rgb))
        d = p["points"][:, 2:3] if "points" in p else p["depth"]      # z of the 3D points = planar depth
        return to_hw(d, *rgb.shape[:2])
    return predict

def moge(version, repo, filename=None):
    import torch, importlib
    MoGeModel = importlib.import_module(f"moge.model.{version}").MoGeModel
    src = hf_checkpoint(repo, filename) if filename else repo
    m = load_strict(lambda: MoGeModel.from_pretrained(src)).to(DEV).eval()
    def predict(rgb, path, K):
        with torch.no_grad(): o = m.infer(chw_float(rgb))
        return to_hw(o["depth"], *rgb.shape[:2])
    return predict

def da3(repo):
    from depth_anything_3.api import DepthAnything3
    m = DepthAnything3.from_pretrained(repo).to(DEV)
    def predict(rgb, path, K):                     # K is never used: RGB only
        H, W = rgb.shape[:2]
        d = np.asarray(m.inference([path]).depth[0], np.float32)
        return to_hw(d, H, W)
    return predict

def mapanything(repo):
    import math
    from mapanything.models import MapAnything
    from mapanything.utils.image import load_images
    m = MapAnything.from_pretrained(repo).to(DEV)
    SIZE = 518
    RUN_NOTES["preprocessing"] = f"load_images resize_mode=longest_side size={SIZE} (keeps the full image; default mode crops wide images)"
    RUN_NOTES["masking"] = "off (apply_mask=False, mask_edges=False), like every other model"
    def predict(rgb, path, K):
        H, W = rgb.shape[:2]
        views = load_images([path], resize_mode="longest_side", size=SIZE)
        try: p = m.infer(views, memory_efficient_inference=False, use_amp=True, amp_dtype="bf16", apply_mask=False, mask_edges=False)[0]
        except TypeError: p = m.infer(views)[0]
        d = p["depth_z"] if "depth_z" in p else p["pts3d_cam"][..., 2]
        d = d.detach().float().squeeze().cpu().numpy()             # (th, tw) at MapAnything's resolution
        th, tw = d.shape
        # undo MapAnything's resize + centre crop exactly (same math as mapanything/utils/cropping.py)
        s = max(tw / W, th / H) + 1e-8
        rw, rh = math.floor(W * s), math.floor(H * s)
        left, top = (rw - tw) // 2, (rh - th) // 2
        lost = 1 - (tw * th) / (rw * rh)
        if lost > 0.05: raise RuntimeError(f"MapAnything cropped {lost:.0%} of the image - back-mapping would be unfair")
        # the rounding strip (< 5%, usually 1-2%) gets the nearest edge values instead of being left empty
        canvas = np.pad(d, ((top, rh - th - top), (left, rw - tw - left)), mode="edge")
        return to_hw(canvas, H, W)
    return predict

def vda(metric):
    # needs: git clone https://github.com/DepthAnything/Video-Depth-Anything  and set VDA_REPO to that folder
    import torch, torch.nn.functional as Fn
    sys.path.insert(0, os.environ.get("VDA_REPO", r"D:\repos\Video-Depth-Anything"))
    from video_depth_anything.video_depth import VideoDepthAnything
    from video_depth_anything.dinov2_layers import attention as A
    from huggingface_hub import hf_hub_download
    # Without xFormers, VDA builds the full attention table (32 frames x all patches) -> 8+ GB.
    # PyTorch's scaled_dot_product_attention computes the SAME result (same 1/sqrt(head_dim) scale,
    # dropout is 0 in eval) block by block, so the table is never stored. Results unchanged, memory much lower.
    def sdpa_forward(self, x, attn_bias=None):
        B, N, C = x.shape
        qkv = self.qkv(x).reshape(B, N, 3, self.num_heads, C // self.num_heads).permute(2, 0, 3, 1, 4)
        x = Fn.scaled_dot_product_attention(qkv[0], qkv[1], qkv[2]).transpose(1, 2).reshape(B, N, C)
        return self.proj_drop(self.proj(x))
    if not getattr(A, "XFORMERS_AVAILABLE", False):
        A.Attention.forward = sdpa_forward; A.MemEffAttention.forward = sdpa_forward
        RUN_NOTES["attention"] = "PyTorch SDPA (xFormers not installed)"
    cfg = dict(encoder="vitl", features=256, out_channels=[256, 512, 1024, 1024])
    repo, fname = (("depth-anything/Metric-Video-Depth-Anything-Large", "metric_video_depth_anything_vitl.pth") if metric
                   else ("depth-anything/Video-Depth-Anything-Large", "video_depth_anything_vitl.pth"))
    try: m = VideoDepthAnything(**cfg, metric=metric)
    except TypeError:
        if metric: raise RuntimeError("this Video-Depth-Anything checkout has no metric=True option; pull the latest repo")
        m = VideoDepthAnything(**cfg)
    m.load_state_dict(torch.load(hf_hub_download(repo, fname), map_location="cpu"), strict=True)
    m = m.to(DEV).eval()
    sizes = [518, 448, 378, 308]                  # official default first; smaller only if the GPU runs out of memory
    def predict_video(rgbs, paths):               # list of HxWx3 RGB frames in time order -> list of HxW
        H, W = rgbs[0].shape[:2]
        while True:
            try:
                depths, _ = m.infer_video_depth(np.stack(rgbs), 10, input_size=sizes[0], device=DEV)
                RUN_NOTES["input_size"] = sizes[0]
                return [to_hw(d, H, W) for d in depths]
            except torch.OutOfMemoryError:
                torch.cuda.empty_cache()
                if len(sizes) == 1: raise
                print(f"out of GPU memory at input_size={sizes[0]}, retrying at {sizes[1]}")
                sizes.pop(0)
    return predict_video

def foundationgeo(repo):
    # needs: git clone https://github.com/mx-liu6/FoundationGeo  then  pip install --no-deps -e .  (MIT license)
    import torch
    from foundationgeo.model.v1 import FoundationGeo
    m = load_strict(lambda: FoundationGeo.from_pretrained(hf_checkpoint(repo))).to(DEV).eval()
    def predict(rgb, path, K):                    # fov_x=None -> the model estimates the camera itself (RGB only)
        with torch.no_grad(): o = m.infer(chw_float(rgb), fov_x=None, apply_mask=True)
        return to_hw(o["depth_metric"], *rgb.shape[:2])
    return predict

def monodepth2(name="mono_640x192"):
    # official steps from nianticlabs/monodepth2 test_simple.py; repo + weights are fetched automatically (resumable)
    import torch, zipfile, urllib.request
    from PIL import Image
    repo = os.environ.get("MD2_REPO", r"D:\repos\monodepth2")
    if not os.path.exists(os.path.join(repo, "networks")):
        subprocess.run(["git", "clone", "--depth", "1", "https://github.com/nianticlabs/monodepth2.git", repo], check=True)
    sys.path.insert(0, repo)
    import networks
    wdir = Path(repo) / "models" / name
    if not (wdir / "depth.pth").exists():
        wdir.mkdir(parents=True, exist_ok=True)
        url = "https://storage.googleapis.com/niantic-lon-static/research/monodepth2/" + name.replace("+", "%2B") + ".zip"
        zp = wdir.parent / (name + ".zip"); urllib.request.urlretrieve(url, zp)
        with zipfile.ZipFile(zp) as z: z.extractall(wdir)
    enc_dict = torch.load(wdir / "encoder.pth", map_location="cpu")
    fh, fw = enc_dict["height"], enc_dict["width"]           # training size (640x192)
    enc = networks.ResnetEncoder(18, False)
    enc.load_state_dict({k: v for k, v in enc_dict.items() if k in enc.state_dict()})
    dec = networks.DepthDecoder(num_ch_enc=enc.num_ch_enc, scales=range(4))
    dec.load_state_dict(torch.load(wdir / "depth.pth", map_location="cpu"))
    enc.to(DEV).eval(); dec.to(DEV).eval()
    RUN_NOTES["weights"] = name
    def predict(rgb, path, K):                    # output = disparity (relative, scale-ambiguous for mono models)
        H, W = rgb.shape[:2]
        im = np.asarray(Image.fromarray(rgb).resize((fw, fh), Image.LANCZOS), np.float32) / 255.0
        x = torch.from_numpy(im).permute(2, 0, 1)[None].to(DEV)
        with torch.no_grad(): disp = dec(enc(x))[("disp", 0)]
        return to_hw(disp, H, W)
    return predict

def pixel_perfect_depth():
    # official steps from gangweix/pixel-perfect-depth run.py (DA2 semantics, 4 sampling steps, seed 666)
    import torch
    ensure_repo("https://github.com/gangweix/pixel-perfect-depth.git", "PPD_REPO", r"D:\repos\pixel-perfect-depth")
    from ppd.utils.set_seed import set_seed
    from ppd.models.ppd import PixelPerfectDepth
    sem = hf_checkpoint("depth-anything/Depth-Anything-V2-Large", "depth_anything_v2_vitl.pth")
    w = hf_checkpoint("gangweix/Pixel-Perfect-Depth", "ppd.pth")
    set_seed(666)
    m = PixelPerfectDepth(semantics_model="DA2", semantics_pth=sem, sampling_steps=4)
    m.load_state_dict(torch.load(w, map_location="cpu"), strict=False)   # strict=False exactly as in the official run.py
    m = m.to(DEV).eval()
    RUN_NOTES["output"] = "normalized log-depth (official eval aligns in log(depth+1) space)"
    def predict(rgb, path, K):
        depth, _ = m.infer_image(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))   # official input is a cv2 BGR image
        return to_hw(depth, *rgb.shape[:2])
    return predict

def pxdepth():
    # PXDepth's own prediction (model.forward). We skip its infer(), which only adds MoGe-2-based metric alignment.
    import torch
    ensure_repo("https://github.com/yuanzhy29/PXDepth.git", "PXDEPTH_REPO", r"D:\repos\PXDepth")
    from pxdepth.model import PXDepth
    from pxdepth.inference.resize import resize_image
    m = PXDepth.from_pretrained(hf_checkpoint("yuanzhy29/PXDepth"), strict=True).to(DEV).eval()
    RUN_NOTES["output"] = "depth_log1p_affine_invariant from model.forward (no MoGe-2 involved)"
    def predict(rgb, path, K):
        H, W = rgb.shape[:2]
        image = torch.from_numpy(rgb.astype(np.float32) / 255.0).permute(2, 0, 1).to(DEV)
        x, _ = resize_image(image, (1022, 770), True, m.patch_size)     # official default: 1022x770 area, aspect kept
        with torch.no_grad(): out = m.forward(x[None], use_fp16=True)
        return to_hw(out["depth_log1p_affine_invariant"], H, W)
    return predict

def online_vda():
    # official steps from FriedFeid/OnlineVideoDepthAnything run.py (config oVDA_c16, input 518, frames float [T,H,W,3] in 0..1)
    import torch, yaml
    repo = ensure_repo("https://github.com/FriedFeid/OnlineVideoDepthAnything.git", "OVDA_REPO", r"D:\repos\OnlineVideoDepthAnything")
    from src.models.video_depth import onlineVideoDepthAnything
    cfg = yaml.safe_load(open(repo / "configs" / "oVDA_c16.yaml"))
    cfg["net"]["use_xformers"] = False
    m = onlineVideoDepthAnything(**cfg["net"])
    m.load_state_dict(torch.load(hf_checkpoint("FriedFeid/oVDA", "oVDA_c16.pth"), map_location="cpu"))
    m.eval()
    def predict_video(rgbs, paths):
        H, W = rgbs[0].shape[:2]
        frames = np.stack(rgbs).astype(np.float32) / 255.0
        pred = m.infer_video_depth(frames, device=DEV, preprocess_device="cpu", input_size=518)   # returns depth only (return_process_res=False)
        pred = np.asarray(pred)                                   # [batch, T, H, W]
        return [to_hw(d, H, W) for d in pred[0]]
    return predict_video

def todo(why):
    def loader(): raise NotImplementedError(why)
    return loader

# ---------------------------------------------------------------- registry
# All models get the RGB image only (K is passed but no loader uses it).
# kind: metric | relative_depth (affine-invariant depth) | relative_disparity (affine-invariant inverse depth)
MODELS = {
    # metric, RGB only (production candidates)
    "depth_pro":          ("metric", lambda: hf("apple/DepthPro-hf", post="target")),
    "unidepth_v1":        ("metric", todo("EXCLUDED: superseded by UniDepth V2 (same authors); also needs xformers")),
    "unidepth_v2":        ("metric", lambda: unidepth(2)),
    "unik3d":             ("metric", unik3d),
    "moge2":              ("metric", lambda: moge("v2", "Ruicheng/moge-2-vitl-normal")),
    "moge3":              ("metric", lambda: moge("v3", "Ruicheng/moge-3-vitl")),
    "da2_metric_outdoor": ("metric", lambda: hf("depth-anything/Depth-Anything-V2-Metric-Outdoor-Large-hf")),
    "da3_nested":         ("metric", lambda: da3("depth-anything/DA3NESTED-GIANT-LARGE")),
    "zoedepth_kitti":     ("metric", todo("EXCLUDED: HF checkpoint outputs ~7x too small depth even on KITTI; HF official pipeline reproduces it (scale 0.152), so not our wrapper. ZoeDepth represented by ZoeDepth-NK")),
    "zoedepth_nk":        ("metric", lambda: hf("Intel/zoedepth-nyu-kitti", post="source", fp16=False)),
    "mapanything":        ("metric", lambda: mapanything("facebook/map-anything")),
    # relative
    "midas_v31":          ("relative_disparity", lambda: hf("Intel/dpt-beit-large-512")),
    "da1_relative":       ("relative_disparity", lambda: hf("LiheYoung/depth-anything-large-hf")),
    "da2_relative":       ("relative_disparity", lambda: hf("depth-anything/Depth-Anything-V2-Large-hf")),
    "da3_mono":           ("relative_depth", lambda: da3("depth-anything/DA3MONO-LARGE")),
    "marigold_v1_0":      ("relative_depth", lambda: marigold("prs-eth/marigold-depth-v1-0")),
    "marigold_v1_1":      ("relative_depth", lambda: marigold("prs-eth/marigold-depth-v1-1")),
    "moge1":              ("relative_depth", lambda: moge("v1", "Ruicheng/moge-vitl")),
    # video models (need consecutive frames; run on the 10-frame clips)
    "vda_metric":         ("metric", lambda: vda(True)),
    "vda_relative":       ("relative_disparity", lambda: vda(False)),
    "online_vda":         ("relative_disparity", online_vda),
    "dvd":                ("relative_depth", todo("NOT SELECTED: built on a large video-diffusion model (Wan2.1), unlikely to fit 8 GB; video depth covered by VDA + Online VDA")),
    "metric_anything_pointmap": ("metric", lambda: moge("v2", "yjh001/metricanything_student_pointmap", "student_pointmap.pt")),  # MoGe-2 architecture
    "foundationgeo":      ("metric", lambda: foundationgeo("mxliu-hku/FoundationGeo-1.1")),
    # not wired yet: official code + weights confirmed, but inference is repo-specific (scripts, not a simple function)
    "pixel_perfect_depth":("relative_log1p", pixel_perfect_depth),
    "pxdepth":            ("relative_log1p", pxdepth),
    "anydepth":           ("relative_depth", todo("NOT SELECTED: lighter decoder on Depth Anything (7 DA models already tested); repo ships only the decoder")),
    "pointdit":           ("relative_depth", todo("NOT SELECTED: larger versions need gated DINOv3 weights; scale type unconfirmed")),
    "infinidepth":        ("relative_depth", todo("EXCLUDED: RGB-only mode runs MoGe-2 internally (depth prompt + camera), so it is not an independent model; MoGe-2 is tested")),
    "depthart_relative":  ("relative_depth", todo("NOT SELECTED: relative variant of a model whose metric version needs intrinsics")),
    "monodepth2":         ("relative_disparity", lambda: monodepth2("mono_640x192")),   # self-supervised, KITTI-trained
    "da1_metric":         ("metric", todo("EXCLUDED: superseded by Depth Anything V2 Metric (same authors); needs old ZoeDepth codebase")),
    "adabins":            ("metric", todo("EXCLUDED: superseded by ZoeDepth (same first author, successor of the bin design); KITTI-only")),
    # EXCLUDED, with reason (kept here so the status table documents why)
    "metric_anything_depthmap": ("metric", todo("EXCLUDED: needs focal length as input (not RGB-only)")),
    "depthart_metric":    ("metric", todo("EXCLUDED: metric models need camera intrinsics (not RGB-only)")),
    "bokehdepth":         ("metric", todo("EXCLUDED: needs FLUX.1-Kontext (12B, gated) - does not fit an 8 GB GPU")),
    "lotus2":             ("relative_depth", todo("EXCLUDED: authors require >= 40 GB GPU memory + gated FLUX.1-dev")),
    "stabledpt":          ("relative_depth", todo("EXCLUDED: no public code or weights found")),
}
VIDEO = {"vda_metric", "vda_relative", "online_vda", "dvd"}

# ---------------------------------------------------------------- main
DENSE_MAX_SIDE = 640

def central(b, W, H):
    x1, y1, x2, y2 = b[:4]; w, h = x2 - x1, y2 - y1
    return (int(max(0, np.floor(x1 + .25 * w))), int(max(0, np.floor(y1 + .25 * h))),
            int(min(W, np.ceil(x2 - .25 * w))), int(min(H, np.ceil(y2 - .25 * h))))

def obj_pred(d, boxes, W, H):
    out = []
    for b in boxes:
        a, c, e, f = central(b, W, H)
        crop = d[c:f, a:e]; crop = crop[np.isfinite(crop)]
        out.append(float(np.median(crop)) if crop.size else np.nan)
    return np.array(out, np.float32)

def run(name):
    import torch
    kind, loader = MODELS[name]
    video = name in VIDEO
    F = pd.read_csv(ROOT / "frames.csv")
    F = (F[F.set == "clip"] if video else F).reset_index(drop=True)      # single-image models: spaced frames AND clips (for speed/jitter)
    dk = ROOT / "dense_keys.txt"
    DENSE = set(dk.read_text().split()) if dk.exists() else set()
    out = ROOT / "preds" / name; out.mkdir(parents=True, exist_ok=True)
    dout = ROOT / "dense" / name
    st = dict(model=name, kind=kind, input="video clip" if video else "single image", ok=False,
              n_frames=len(F), n_done=0, error="")
    def done(key):
        return (out / f"{key}.npz").exists() and (key not in DENSE or (dout / f"{key}.npy").exists())
    def write(): (out / "_status.json").write_text(json.dumps(st, indent=1))
    todo_keys = [k for k in F["key"] if not done(k)]
    st["n_done"] = len(F) - len(todo_keys)
    if not todo_keys:
        old = json.loads((out / "_status.json").read_text()) if (out / "_status.json").exists() else {}
        old.update(ok=True, n_done=len(F), n_frames=len(F)); st = old; write()
        print(f"{name}: all {len(F)} frames already done"); return
    try:
        t0 = time.perf_counter(); predict = loader(); st["load_s"] = round(time.perf_counter() - t0, 1)
    except Exception:
        st["error"] = "LOAD: " + traceback.format_exc()[-1500:]; write(); print(st["error"]); return
    if torch.cuda.is_available(): torch.cuda.reset_peak_memory_stats()
    lat_file = out / "_latency_ms.txt"
    fails = 0
    def save_frame(r, d):
        g = np.load(ROOT / r["gt_file"])
        np.savez_compressed(out / f"{r['key']}.npz", pz=d[g["v"], g["u"]].astype(np.float32),
                            obj=obj_pred(d, g["boxes"], int(r["W"]), int(r["H"])))
        if r["key"] in DENSE:
            dout.mkdir(parents=True, exist_ok=True)
            s = DENSE_MAX_SIDE / max(d.shape)
            small = cv2.resize(np.nan_to_num(d, nan=0, posinf=0, neginf=0), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            np.save(dout / f"{r['key']}.npy", small.astype(np.float16))
        st["n_done"] += 1
    def log_latency(ms):
        with open(lat_file, "a") as f: f.write(f"{ms:.2f}\n")
    t_last = time.time()
    if not video:
        last_img, last_d = None, None                     # the same image appears as a spaced AND a clip frame: predict once
        for i, r in F[F["key"].isin(todo_keys)].sort_values("image").iterrows():
            if r["image"] == last_img:
                save_frame(r, last_d); continue
            rgb = cv2.cvtColor(cv2.imread(str(ROOT / r["image"])), cv2.COLOR_BGR2RGB)
            K = np.array([[r.fx, 0, r.cx], [0, r.fy, r.cy], [0, 0, 1]], np.float64)
            try:
                torch.cuda.synchronize(); t0 = time.perf_counter()
                d = predict(rgb, str(ROOT / r["image"]), K)
                torch.cuda.synchronize(); log_latency(1000 * (time.perf_counter() - t0))
                d = np.asarray(d, np.float32); last_img, last_d = r["image"], d
                if d.shape != (r["H"], r["W"]): raise ValueError(f"output shape {d.shape} != image {(r['H'], r['W'])}")
            except Exception:
                fails += 1; st["error"] = f"FRAME {r['key']}: " + traceback.format_exc()[-1200:]; print(st["error"])
                if fails >= 5: break
                continue
            save_frame(r, d)
            if time.time() - t_last > 60: write(); t_last = time.time(); print(f"  {st['n_done']}/{len(F)}", flush=True)
    else:
        todo_set = set(todo_keys)
        for (seq, cid), c in F.groupby(["seq_id", "clip_id"], sort=False):
            c = c.sort_values("clip_pos")
            if not (set(c["key"]) & todo_set): continue
            rgbs = [cv2.cvtColor(cv2.imread(str(ROOT / im)), cv2.COLOR_BGR2RGB) for im in c["image"]]
            try:
                torch.cuda.synchronize(); t0 = time.perf_counter()
                ds = predict(rgbs, [str(ROOT / im) for im in c["image"]])
                torch.cuda.synchronize(); log_latency(1000 * (time.perf_counter() - t0) / len(rgbs))
                if len(ds) != len(rgbs): raise ValueError(f"{len(ds)} outputs for {len(rgbs)} frames")
            except Exception:
                fails += 1; st["error"] = f"CLIP {seq}/{cid}: " + traceback.format_exc()[-1200:]; print(st["error"])
                if fails >= 3: break
                continue
            for r, d in zip(c.to_dict("records"), ds):
                if r["key"] in todo_set: save_frame(r, np.asarray(d, np.float32))
            if time.time() - t_last > 60: write(); t_last = time.time(); print(f"  {st['n_done']}/{len(F)}", flush=True)
    lat = np.loadtxt(lat_file, ndmin=1) if lat_file.exists() and lat_file.stat().st_size else np.array([])
    lat = lat[3:] if len(lat) > 10 else lat                                   # drop warm-up
    st.update(ok=st["n_done"] == len(F),
              ms_p50=float(np.percentile(lat, 50)) if len(lat) else None,
              ms_p95=float(np.percentile(lat, 95)) if len(lat) else None,
              peak_vram_gb=round(torch.cuda.max_memory_allocated() / 1e9, 2))
    if RUN_NOTES: st["notes"] = dict(RUN_NOTES)
    if st["ok"]: st["error"] = ""
    write()
    print(f"{name}: {st['n_done']}/{len(F)} frames | p50 {st['ms_p50']} ms | {st['peak_vram_gb']} GB")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("model", nargs="?"); ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list or not a.model:
        for k, (kind, _) in MODELS.items(): print(f"{k:26s} {kind}")
        sys.exit(0)
    run(a.model)
