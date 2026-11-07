"""
22_audit_kit.py  -  Step 10b: blind manual-audit kit for the collision-risk events (VISDRONE_DEPTH_DECISIONS.md, A1-A10).

  python scripts/22_audit_kit.py [configs/risk.yaml]

Takes the val pipeline events (vehicle-involved, TTC <= 2 s) from step 10a, draws a stratified random sample (seeded),
and makes for every sampled event a slow, zoomed, looping GIF of just the two objects (red / blue boxes + their paths).
Two labelling pages (Saika, Mahdia) with keyboard labelling are written; 10 events are shared for an agreement check.
The pages show NO depth / gate / reference information (blind labelling).
Output: results/step10/val/audit/ (gifs/, labeler_saika.html, labeler_mahdia.html, audit_mahdia.zip, sample.csv)
"""
import importlib.util
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

CONF = sys.argv[1] if len(sys.argv) > 1 else "configs/risk.yaml"
spec = importlib.util.spec_from_file_location("risk", Path(__file__).resolve().parent / "21_risk.py")
sys.argv = [sys.argv[0], CONF]
risk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(risk)
CFG = risk.CFG
A = yaml.safe_load(open(CONF)).get("audit", {})
SEED, N_EACH, N_SHARED = A.get("seed", 0), A.get("events_per_person", 35), A.get("shared_events", 10)
T0, GATE_MODEL = A.get("ttc_threshold_s", 2.0), A.get("strata_model", "unik3d")
BINS = A.get("strata_bins", [0.0, 0.3, 0.5, 100.0])
OUT = risk.OUT / A.get("folder", "audit")
PAIRS = A.get("pairs", "vehicle")                    # vehicle | two-wheeler
ONLY = A.get("only")                                 # e.g. "saika": one annotator labels everything


def sample_events():
    E = pd.read_csv(risk.OUT / "events_pipeline.csv")
    R = pd.read_csv(risk.OUT / "events_reference.csv")
    if PAIRS == "two-wheeler":                        # motorcycle / bicycle / tricycle with each other or with a pedestrian
        E = E[(E.min_tstar_s <= T0) & E.pair_type.astype(str).isin(["cyclist-cyclist", "cyclist-pedestrian"])].copy()
    else:
        E = E[(E.min_tstar_s <= T0) & E.pair_type.astype(str).str.contains("vehicle")].copy()
    R = R[R.min_tstar_s <= T0]
    E["in_reference"] = [(not pd.isna(r.ga)) and (not pd.isna(r.gb)) and
                         len(R[(R.seq == r.seq) & (((R.a == r.ga) & (R.b == r.gb)) | ((R.a == r.gb) & (R.b == r.ga)))]) > 0
                         for r in E.itertuples()]
    E["stratum"] = pd.cut(E[f"dlogp_{GATE_MODEL}"].fillna(0), BINS, labels=False, include_lowest=True)
    if len(E) <= A.get("all_if_at_most", 0):                  # R25: few events -> label ALL of them
        S = E.sample(frac=1, random_state=SEED).reset_index().rename(columns={"index": "event_row"})
        S["event_id"] = [f"E{i + 1:03d}" for i in range(len(S))]
        S["weight"] = 1.0
        shared = set(S.event_id[:min(N_SHARED, len(S))])
        S["annotators"] = ["saika+mahdia" if e in shared else "saika" for e in S.event_id]
        if ONLY:
            S["annotators"] = ONLY
        return S, len(E)
    total = 2 * N_EACH + N_SHARED - N_SHARED          # unique events = 2 * own + shared - shared ... computed below
    n_unique = 2 * (N_EACH - N_SHARED) + N_SHARED
    rng = np.random.default_rng(SEED)
    per = [n_unique // len(BINS[:-1])] * len(BINS[:-1])
    per[0] += n_unique - sum(per)
    picks = []
    for s, n in enumerate(per):
        g = E[E.stratum == s]
        take = g.sample(n=min(n, len(g)), random_state=int(rng.integers(1e9))) if len(g) else g
        picks.append(take)
    S = pd.concat(picks)
    if len(S) < n_unique:                                 # a stratum was too small: fill from the rest
        rest = E.drop(S.index)
        S = pd.concat([S, rest.sample(n=min(n_unique - len(S), len(rest)), random_state=SEED)])
    S = S.sample(frac=1, random_state=SEED).reset_index().rename(columns={"index": "event_row"})
    S["event_id"] = [f"E{i + 1:03d}" for i in range(len(S))]
    weights = E.groupby("stratum").size() / S.groupby("stratum").size()       # for population estimates later
    S["weight"] = S.stratum.map(weights)
    shared = list(S.event_id[:N_SHARED])
    rest = list(S.event_id[N_SHARED:])
    half = len(rest) // 2
    S["annotators"] = ["saika+mahdia" if e in shared else ("saika" if e in rest[:half] else "mahdia") for e in S.event_id]
    if ONLY:
        S["annotators"] = ONLY
    return S, len(E)


def make_gif(row, frames, Tbox, path):
    from PIL import Image, ImageDraw
    a, b = int(row.a), int(row.b)
    f0, f1 = max(1, int(row.start) - 15), min(len(frames), int(row.end) + 15)
    if f1 - f0 > 120:
        f1 = f0 + 120
    ta, tb = Tbox[Tbox.tid == a].set_index("frame"), Tbox[Tbox.tid == b].set_index("frame")
    both = pd.concat([ta.loc[ta.index.isin(range(f0, f1 + 1))], tb.loc[tb.index.isin(range(f0, f1 + 1))]])
    x0, y0 = both.x.min(), both.y.min()
    x1, y1 = (both.x + both.w).max(), (both.y + both.h).max()
    cx, cy, side = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) * 1.6 + 40
    W, H = Image.open(frames[0]).size
    side = min(side, W, H)
    L, Tp = int(np.clip(cx - side / 2, 0, W - side)), int(np.clip(cy - side / 2, 0, H - side))
    scale = 360 / side
    out, trail_a, trail_b = [], [], []
    for f in range(f0, f1 + 1, 2):                                   # every 2nd frame, shown at 1/4 speed
        im = Image.open(frames[f - 1]).convert("RGB").crop((L, Tp, L + int(side), Tp + int(side))).resize((360, 360))
        d = ImageDraw.Draw(im)
        for tr, track, col in ((trail_a, ta, (230, 30, 30)), (trail_b, tb, (30, 90, 230))):
            if f in track.index:
                r = track.loc[f]
                bx = [(r.x - L) * scale, (r.y - Tp) * scale, (r.x + r.w - L) * scale, (r.y + r.h - Tp) * scale]
                tr.append(((bx[0] + bx[2]) / 2, bx[3]))
                d.rectangle(bx, outline=col, width=3)
            if len(tr) > 1:
                d.line(tr, fill=col, width=2)
        if row.start <= f <= row.end:
            d.rectangle([0, 0, 359, 359], outline=(255, 200, 0), width=4)  # yellow frame = the rule fires here
        out.append(im)
    out[0].save(path, save_all=True, append_images=out[1:], duration=4 * 2 * 1000 // CFG["fps"], loop=0)


HTML = """<!doctype html><html><head><meta charset="utf-8"><title>Risk audit - NAME</title>
<style>body{font-family:Arial,sans-serif;background:#111;color:#eee;margin:0;padding:16px;text-align:center}
#img{width:540px;height:540px;image-rendering:pixelated;border:1px solid #444}
.k{display:inline-block;margin:6px;padding:10px 14px;border-radius:6px;background:#2a2a2a;cursor:pointer;font-size:15px}
.k b{color:#ffd400}#bar{height:8px;background:#333;margin:10px auto;width:540px}#fill{height:8px;background:#3c3;width:0}
#help{max-width:760px;margin:10px auto;text-align:left;font-size:13px;color:#bbb}button{font-size:15px;padding:8px 14px}</style></head>
<body><h3>Risk audit - NAME &nbsp; <span id="pos"></span></h3><div id="bar"><div id="fill"></div></div>
<img id="img"><div>
<span class="k" onclick="lab(1)"><b>1</b> real conflict</span><span class="k" onclick="lab(2)"><b>2</b> no risk</span>
<span class="k" onclick="lab(3)"><b>3</b> tracking error</span><span class="k" onclick="lab(4)"><b>4</b> can't tell</span>
<span class="k" onclick="back()"><b>Backspace</b> go back</span></div>
<div id="done" style="display:none"><h2>All done - thank you!</h2><button onclick="dl()">Download labels (CSV)</button></div>
<div id="help"><b>What you see:</b> the two objects in <span style="color:#e61e1e">red</span> and <span style="color:#1e5ae6">blue</span>,
with the paths they drove; slowed down 4x, looping. A <span style="color:#ffd400">yellow border</span> = the moment the rule says
"collision risk".<br><b>1 real conflict</b> - their paths really meet (within about one car length); one would have to brake or swerve.
<br><b>2 no risk</b> - they pass with a clear gap, or one is parked / waiting, or they move side by side.
<br><b>3 tracking error</b> - a box jumps, sits on the wrong thing, two boxes on one object, or the box is not on a road user.
<br><b>4 can't tell</b> - use it whenever you are unsure. Your answers save automatically; you can close and continue later.
<br><button onclick="dl()">Download labels so far (CSV)</button></div>
<script>const EV=EVENTS;const KEY="riskaudit_NAME";let L=JSON.parse(localStorage.getItem(KEY)||"{}");
let i=EV.findIndex(e=>!(e in L));if(i<0)i=EV.length;
function show(){document.getElementById("fill").style.width=(100*Object.keys(L).length/EV.length)+"%";
if(i>=EV.length){document.getElementById("img").style.display="none";document.getElementById("done").style.display="block";
document.getElementById("pos").textContent=EV.length+" / "+EV.length;return;}
document.getElementById("img").style.display="inline";document.getElementById("done").style.display="none";
document.getElementById("img").src="gifs/"+EV[i]+".gif";document.getElementById("pos").textContent=(i+1)+" / "+EV.length;}
const NAMES={1:"real conflict",2:"no risk",3:"tracking error",4:"cannot tell"};
function lab(k){if(i>=EV.length)return;L[EV[i]]=NAMES[k];localStorage.setItem(KEY,JSON.stringify(L));i++;show();}
function back(){if(i>0){i--;show();}}
function dl(){let s="event_id,annotator,label\\n";for(const e of EV){if(e in L)s+=e+",NAME,"+L[e]+"\\n";}
const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([s],{type:"text/csv"}));a.download="labels_NAME.csv";a.click();}
document.addEventListener("keydown",ev=>{if("1234".includes(ev.key))lab(+ev.key);if(ev.key==="Backspace"){ev.preventDefault();back();}});
show();</script></body></html>"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "gifs").mkdir(exist_ok=True)
    S, n_pop = sample_events()
    S.to_csv(OUT / "sample.csv", index=False)                       # contains depth / reference info: do NOT open while labelling
    split_dir = risk.find_split_dir(Path(CFG["visdrone_root"]), risk.SPLIT)
    for seq, g in S.groupby("seq"):
        frames = risk.frame_paths(split_dir, seq)
        trk = risk.read_mot(Path(CFG["tracker_run"]) / risk.SPLIT / f"{seq}.txt")
        Tbox = risk.clean_tracks(trk[["frame", "id", "x", "y", "w", "h", "cls"]])
        for r in g.itertuples():
            p = OUT / "gifs" / f"{r.event_id}.gif"
            if not p.exists():
                make_gif(r, frames, Tbox, p)
        print(f"  {seq}: {len(g)} GIFs", flush=True)
    for name in ([ONLY] if ONLY else ["saika", "mahdia"]):
        ev = list(S[S.annotators.str.contains(name)].event_id)
        rng = np.random.default_rng(SEED + (1 if name == "mahdia" else 0))
        ev = list(rng.permutation(ev))
        tag = f"{name}_{A['tag']}" if A.get("tag") else name          # v3: own name -> own saved progress + own CSV name
        html = HTML.replace("NAME", tag).replace("EVENTS", json.dumps(ev))
        (OUT / f"labeler_{name}.html").write_text(html, encoding="utf-8")
        print(f"labeler_{name}.html: {len(ev)} events")
    if ONLY:
        print(f"sampled {len(S)} of {n_pop} {PAIRS} events (TTC <= {T0} s), all for {ONLY}")
        print("AUDIT KIT READY")
        return
    with zipfile.ZipFile(OUT / "audit_mahdia.zip", "w") as z:
        z.write(OUT / "labeler_mahdia.html", "audit_mahdia/labeler_mahdia.html")
        for e in S[S.annotators.str.contains("mahdia")].event_id:
            z.write(OUT / "gifs" / f"{e}.gif", f"audit_mahdia/gifs/{e}.gif")
    print(f"sampled {len(S)} of {n_pop} vehicle-involved events (TTC <= {T0} s); Mahdia's package: {OUT / 'audit_mahdia.zip'}")
    print("AUDIT KIT READY")


if __name__ == "__main__":
    main()
