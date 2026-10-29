"""Loaders that did not exist in the FYP runner. Same contract as the FYP loaders:
loader(...) -> predict(rgb uint8 HxWx3, image_path, K 3x3) -> HxW raw output.

STATUS (2026-10-24): MoGe-2-Aerial and DepthART follow the official repo code (read 24 Oct); the others follow the
official READMEs. None has run yet. The smoke test is what verifies them;
until a model passes it, its numbers are not trusted. Anything a loader changes from defaults goes in RUN_NOTES.
"""
import numpy as np

from models.fyp import fyp_module

RUN_NOTES = {}
# utils3d commit pinned by the AerialMetric MoGe fork (MoGe/pyproject.toml, checked 2026-10-25)
UTILS3D_AERIAL = "3fab839f0be9931dac7c8488eb0e1600c236e183"


def moge2_aerial(repos):
    # Official AerialMetric loader (checked 24 Oct in github.com/kuieless/AerialMetric, demo_infer.py):
    # MoGe-2 ViT-L + LoRA (rank 96), built by MogeLoRAEngine from the repo's own MoGe fork.
    # The weight file (Moge2-Aerial.pt) is in the Hugging Face dataset repo, folder weights/.
    import os
    import sys
    from huggingface_hub import hf_hub_download, list_repo_files
    import subprocess
    m = fyp_module()
    repo = m.ensure_repo("https://github.com/kuieless/AerialMetric.git", "AERIALMETRIC_REPO", r"D:\repos\AerialMetric")
    # The AerialMetric MoGe fork needs a NEWER utils3d (it calls utils3d.pt) than the one the FYP models use.
    # Installing it into the main Python could break MoGe-2 / Metric Anything, so it goes into a private folder
    # that only this model's process puts first on its path (each model runs in its own process).
    deps = os.path.join(str(repo), "_aerial_deps")
    if not os.path.isdir(os.path.join(deps, "utils3d")):
        subprocess.run([sys.executable, "-m", "pip", "install", "--no-deps", "--target", deps,
                        "git+https://github.com/EasternJournalist/utils3d.git@" + UTILS3D_AERIAL], check=True)
    for name in [k for k in sys.modules if k == "utils3d" or k.startswith("utils3d.")]:
        del sys.modules[name]                               # forget any older utils3d already imported
    sys.path.insert(0, deps)
    sys.path.insert(0, os.path.join(str(repo), "MoGe"))     # its MoGe fork must win over the pip-installed moge
    from moge.scripts.a_infer_lora96_norm import MogeLoRAEngine
    import utils3d
    RUN_NOTES["utils3d"] = f"{UTILS3D_AERIAL[:7]} from {os.path.dirname(utils3d.__file__)}"
    r = repos[0]
    try:
        files = list_repo_files(r["id"], repo_type=r.get("type", "model"))
        cands = [f for f in files if f.lower().endswith(".pt") and "aerial" in f.lower()]
    except Exception:                                       # offline full run: use the file found in the smoke test
        cands = ["weights/Moge2-Aerial.pt"]
    RUN_NOTES.update(repo=r["id"], weight_candidates=cands)
    if len(cands) != 1:
        raise RuntimeError(f"expected one Moge2-Aerial .pt file in {r['id']}, found {cands} -> send this message to Claude")
    local = hf_hub_download(r["id"], cands[0], repo_type=r.get("type", "model"))
    model = MogeLoRAEngine(local, device=m.DEV, fp16=False, lora_rank=96, intrinsics_mode="none").model
    RUN_NOTES.update(checkpoint=cands[0], lora_rank=96, input="full-size photo, same call as the MoGe-2 baseline")

    def predict(rgb, path, K):
        import torch
        with torch.no_grad():
            o = model.infer(m.chw_float(rgb))
        return m.to_hw(o["depth"], *rgb.shape[:2])
    return predict


def metric3d_v2(variant="metric3d_vit_large"):
    # Official Metric3D v2 README steps: resize to fit 616x1064 (ViT), pad with the ImageNet mean,
    # predict canonical depth, multiply by fx / 1000 (fx of the resized image).
    # The README also clamps depth to 300 m: NOT done here, because drone scenes go far beyond 300 m.
    import cv2
    import torch
    m = fyp_module()
    model = torch.hub.load("yvanyin/metric3d", variant, pretrain=True, trust_repo=True).to(m.DEV).eval()
    RUN_NOTES.update(variant=variant, input="fit into 616x1064 + mean padding (README)",
                     clamp="none (README clamps at 300 m; drone depths are larger)")
    mean = torch.tensor([123.675, 116.28, 103.53]).float()[:, None, None]
    std = torch.tensor([58.395, 57.12, 57.375]).float()[:, None, None]

    def predict(rgb, path, K):
        H, W = rgb.shape[:2]
        ih, iw = 616, 1064
        s = min(ih / H, iw / W)
        img = cv2.resize(rgb, (int(W * s), int(H * s)), interpolation=cv2.INTER_LINEAR)
        fx = float(K[0, 0]) * s
        h, w = img.shape[:2]
        ph, pw = ih - h, iw - w
        top, left = ph // 2, pw // 2
        img = cv2.copyMakeBorder(img, top, ph - top, left, pw - left, cv2.BORDER_CONSTANT, value=[123.675, 116.28, 103.53])
        x = ((torch.from_numpy(img.transpose(2, 0, 1)).float() - mean) / std)[None].to(m.DEV)
        with torch.no_grad():
            d, _, _ = model.inference({"input": x})
        d = d.squeeze()[top:ih - (ph - top), left:iw - (pw - left)]
        return m.to_hw(d, H, W) * (fx / 1000.0)
    return predict


def da3_metric(repo="depth-anything/DA3METRIC-LARGE"):
    # DA3 README: metric depth = focal (pixels) * network output / 300.
    # The output comes at DA3's processing resolution, so the focal length is scaled to that width.
    from depth_anything_3.api import DepthAnything3
    m = fyp_module()
    model = DepthAnything3.from_pretrained(repo).to(m.DEV)
    RUN_NOTES["formula"] = "focal_px * output / 300, focal scaled to the output width"

    def predict(rgb, path, K):
        H, W = rgb.shape[:2]
        out = np.asarray(model.inference([path]).depth[0], np.float32)
        f = float(K[0, 0]) * out.shape[1] / W
        return m.to_hw(out * f / 300.0, H, W)
    return predict


def depthart_metric(size="l", domain="outdoor"):
    # Official DepthART metric steps (checked 24 Oct in github.com/xuefeng-cvr/DepthART, metric/infer_image.py):
    # BGR image + pixel intrinsics -> keep-aspect resize to >= 448x448, K updated -> model(image, K) -> metres.
    # NOTE: the outdoor model is built with max_depth = 80 m, so drone distances beyond that will saturate.
    import importlib.util
    import os
    import sys
    import cv2
    import torch
    import torch.nn.functional as F
    from huggingface_hub import hf_hub_download
    m = fyp_module()
    repo = m.ensure_repo("https://github.com/xuefeng-cvr/DepthART.git", "DEPTHART_REPO", r"D:\repos\DepthART")
    metric_dir = os.path.join(str(repo), "metric")
    sys.path.insert(0, metric_dir)
    # DepthART's helper file is called common.py, like ours: load it under another name
    spec = importlib.util.spec_from_file_location("depthart_common", os.path.join(metric_dir, "common.py"))
    dcommon = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dcommon)
    from model import load_model
    ckpt = hf_hub_download("Fengxue93/DepthART", f"metric/depthart_metric_{domain}_{size}_448.pth")
    model = load_model(ckpt, size.upper(), domain, m.DEV)
    RUN_NOTES.update(checkpoint=f"metric/depthart_metric_{domain}_{size}_448.pth", input="448 lower-bound resize (official)",
                     max_depth="80 m (outdoor model design)", selective_scan="reference PyTorch fallback (CUDA extension not built)")

    def predict(rgb, path, K):
        H, W = rgb.shape[:2]
        tensor, Kt = dcommon.preprocess(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), np.asarray(K, np.float32), 448, 448)
        with torch.inference_mode():
            p = model(tensor.to(m.DEV), Kt.to(m.DEV))[:, None]
            p = F.interpolate(p, (H, W), mode="bilinear", align_corners=True)[0, 0]
        return p.float().cpu().numpy()
    return predict


def unidepth_v2_cam():
    # same model as the FYP 'unidepth_v2', but given the true camera matrix
    import torch
    from unidepth.models import UniDepthV2
    m = fyp_module()
    model = UniDepthV2.from_pretrained("lpiccinelli/unidepth-v2-vitl14").to(m.DEV).eval()
    RUN_NOTES["camera"] = "true intrinsics passed as a 3x3 tensor"

    def predict(rgb, path, K):
        Kt = torch.from_numpy(np.asarray(K, np.float32)).to(m.DEV)
        with torch.no_grad():
            p = model.infer(m.chw_uint8(rgb), Kt)
        return m.to_hw(p["depth"], *rgb.shape[:2])
    return predict


def unik3d_cam():
    # same model as the FYP 'unik3d', but given the true camera as a pinhole camera
    import torch
    from unik3d.models import UniK3D
    from unik3d.utils.camera import Pinhole
    m = fyp_module()
    model = UniK3D.from_pretrained("lpiccinelli/unik3d-vitl").to(m.DEV).eval()

    def predict(rgb, path, K):
        Kt = torch.from_numpy(np.asarray(K, np.float32)).to(m.DEV)
        try:
            cam = Pinhole(K=Kt[None])
            RUN_NOTES["camera"] = "Pinhole(K=1x3x3)"
        except Exception:
            cam = Pinhole(K=Kt)
            RUN_NOTES["camera"] = "Pinhole(K=3x3)"
        with torch.no_grad():
            p = model.infer(m.chw_uint8(rgb), camera=cam)
        d = p["points"][:, 2:3] if "points" in p else p["depth"]
        return m.to_hw(d, *rgb.shape[:2])
    return predict
