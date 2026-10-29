"""Scale check: is a model's metric scale on drone photos a MODEL result or a LOADER mistake? (decision log section 18)

Usage:  python run.py scale-check            (runs every model below, each in its own process / Python env)
        python -m eval.scale_check --model depth_pro
For 5 of the pinned smoke images (3 Decoupled + 2 Oblique) it computes the median GT / prediction ratio
(1.00 = perfect scale) for the loader as used in the smoke test AND for the other plausible ways of turning the
model's raw output into metres. It also prints the camera's true field of view, which checks our conversion of
AerialMetric's normalized intrinsics (the Decoupled flights used 63 / 83 degree lenses).
  depth_pro   : loader uses Depth Pro's OWN focal-length guess -> compare with the TRUE focal length
  da3_metric  : metric = focal * output / 300 -> focal at DA3's working resolution (loader) vs at photo resolution;
                fx only (loader) vs mean of fx and fy (README)
  metric3d_v2 : depth * fx / 1000 -> fx of the resized 616x1064 input (loader, README) vs fx of the original photo
If one alternative lands near 1 while the loader's version does not, the loader is wrong; if all are far off,
it is the model.
Writes: SCRATCH_ROOT/scale_check/<model>.json (finished models are skipped on rerun)
"""
import argparse
import json
import math
import time

import config                                    # sets cache folders before torch is imported
from common import atomic_write_json, log, meta_block
from eval.smoke import SMOKE_DIR, load_item

OUT_DIR = config.SCRATCH_ROOT / "scale_check"
MODELS = {"depth_pro": "default", "metric3d_v2": "default", "da3_metric": "da3"}


def pick_items():
    items = json.loads((SMOKE_DIR / "smoke_items.json").read_text())["items"]
    dec = [i for i in items if i["subset"] == "decoupled"][:3]
    obl = [i for i in items if i["subset"] == "oblique"][:2]
    return dec + obl


def median_ratio(pred, gt, valid):
    import numpy as np
    p, g = pred[valid], gt[valid]
    ok = np.isfinite(p) & (p > 0)
    return float(np.median(g[ok] / p[ok])) if ok.sum() > 100 else None


def resize_to(d, shape):
    import cv2
    import numpy as np
    d = np.asarray(d, np.float32).squeeze()
    return d if d.shape == tuple(shape) else cv2.resize(d, (shape[1], shape[0]), interpolation=cv2.INTER_LINEAR)


def depth_pro():
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    proc = AutoImageProcessor.from_pretrained("apple/DepthPro-hf")
    model = AutoModelForDepthEstimation.from_pretrained("apple/DepthPro-hf").to("cuda").eval()

    def run(rgb, K):
        H, W = rgb.shape[:2]
        inp = proc(images=Image.fromarray(rgb), return_tensors="pt").to("cuda")
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):     # same settings as the FYP loader
            out = model(**inp)
        inv = out.predicted_depth.float()[0]
        fov_est = float(out.field_of_view.float()[0])
        f_est = 0.5 * W / math.tan(0.5 * math.radians(fov_est))
        f_true = float(K[0, 0])
        inv = torch.nn.functional.interpolate(inv[None, None], size=(H, W), mode="bilinear")[0, 0].cpu().numpy()
        to_depth = lambda f: 1.0 / (inv * W / f).clip(1e-4, 1e4)               # Depth Pro's own post-processing formula
        return {"loader (own focal guess)": to_depth(f_est), "with TRUE focal": to_depth(f_true)}, \
               dict(fov_est_deg=round(fov_est, 1), f_est_px=round(f_est, 1), f_true_px=round(f_true, 1))
    return run


def metric3d_v2():
    import cv2
    import torch
    model = torch.hub.load("yvanyin/metric3d", "metric3d_vit_large", pretrain=True, trust_repo=True).to("cuda").eval()
    mean = torch.tensor([123.675, 116.28, 103.53]).float()[:, None, None]
    std = torch.tensor([58.395, 57.12, 57.375]).float()[:, None, None]

    def run(rgb, K):
        H, W = rgb.shape[:2]
        ih, iw = 616, 1064
        s = min(ih / H, iw / W)
        img = cv2.resize(rgb, (int(W * s), int(H * s)), interpolation=cv2.INTER_LINEAR)
        h, w = img.shape[:2]
        ph, pw = ih - h, iw - w
        top, left = ph // 2, pw // 2
        img = cv2.copyMakeBorder(img, top, ph - top, left, pw - left, cv2.BORDER_CONSTANT, value=[123.675, 116.28, 103.53])
        x = ((torch.from_numpy(img.transpose(2, 0, 1)).float() - mean) / std)[None].to("cuda")
        with torch.no_grad():
            d, _, _ = model.inference({"input": x})
        d = d.squeeze()[top:ih - (ph - top), left:iw - (pw - left)].float().cpu().numpy()
        canon = resize_to(d, (H, W))
        fx = float(K[0, 0])
        return {"loader (fx of resized input)": canon * fx * s / 1000.0, "fx of original photo": canon * fx / 1000.0}, \
               dict(fx_px=round(fx, 1), resize_factor=round(s, 3), canonical_mean=round(float(canon.mean()), 2))
    return run


def da3_metric():
    import numpy as np
    from depth_anything_3.api import DepthAnything3
    model = DepthAnything3.from_pretrained("depth-anything/DA3METRIC-LARGE").to("cuda")

    def run(rgb, K, path):
        H, W = rgb.shape[:2]
        out = np.asarray(model.inference([path]).depth[0], np.float32)
        r = out.shape[1] / W
        fx, fy = float(K[0, 0]), float(K[1, 1])
        net = resize_to(out, (H, W))
        return {"loader (fx at DA3 resolution)": net * fx * r / 300.0,
                "mean(fx,fy) at DA3 resolution": net * (fx + fy) / 2 * r / 300.0,
                "fx at photo resolution": net * fx / 300.0}, \
               dict(da3_output_hw=list(out.shape), fx_px=round(fx, 1), fy_px=round(fy, 1))
    return run


def main(name):
    import numpy as np
    out_path = OUT_DIR / f"{name}.json"
    if out_path.exists():
        log(f"{name}: already done - skipped")
        return
    items = pick_items()
    log(f"{name}: loading")
    run = {"depth_pro": depth_pro, "metric3d_v2": metric3d_v2, "da3_metric": da3_metric}[name]()
    rows = []
    for it in items:
        rgb, K, gt, valid = load_item(it, 1000.0, None)
        H, W = rgb.shape[:2]
        fov_true = math.degrees(2 * math.atan(0.5 * W / K[0, 0]))
        t0 = time.time()
        res = run(rgb, K, it["image"]) if name == "da3_metric" else run(rgb, K)
        preds, info = res
        ratios = {k: median_ratio(resize_to(v, gt.shape), gt, valid) for k, v in preds.items()}
        rows.append(dict(item=it["item"], subset=it["subset"], true_fov_x_deg=round(fov_true, 1),
                         gt_median_m=round(float(np.median(gt[valid])), 1), ratios=ratios, info=info,
                         s=round(time.time() - t0, 1)))
        log(f"  {it['subset']:9s} true FOV {fov_true:5.1f} deg | " + " | ".join(f"{k}: {v:.2f}" for k, v in ratios.items() if v)
            + f" | {info}")
    summary = {k: round(float(np.median([r['ratios'][k] for r in rows if r['ratios'][k]])), 2) for k in rows[0]["ratios"]}
    atomic_write_json(out_path, dict(model=name, summary_median_gt_over_pred=summary, rows=rows,
                                     meta=meta_block(config.REPO)))
    log(f"{name}: median GT/pred -> {summary}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, choices=sorted(MODELS))
    main(ap.parse_args().model)
