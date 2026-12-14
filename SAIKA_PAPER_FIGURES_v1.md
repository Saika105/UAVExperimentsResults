# Saika's Figures for the UAV Paper (v1)

All figures Saika makes for the paper, where each file is, and its caption. Every figure must use Times New Roman.
Figures 2, 4 and 8 are Mahdia's and are not listed here.

## All figures

| Fig. | What it shows | Section | File | Status | Note |
|---|---|---|---|---|---|
| Fig. 1 | Whole pipeline (shared with Mahdia) | IV (opening) | Mahdia's `fig00_pipeline` with Saika's three boxes added in PowerPoint | To do | Saika adds her boxes in PowerPoint, Times New Roman, saves PDF and PNG |
| Fig. 3 | Conflict-detector flowchart | IV-E | Saika's first PowerPoint version (green/blue) | To do | Set text to Times New Roman, save PDF and PNG |
| Fig. 5 | Metric scale of each depth model | V-D | `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\figures\fig2_metric_scale_v2.pdf` (+ `.png`) | Done | Caption below |
| Fig. 6 | Depth weight against HOTA and ID switches | V-E | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\figures\fig_depth_weight_val_v2.pdf` (+ `.png`) | Done | Caption below |
| Fig. 7 | Depth gate against range filter against size filter | V-F | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\figures\fig_gate_vs_range_v2.pdf` (+ `.png`) | Done | Caption below |
| Fig. 9(b) | One frame of the final output video | V-I | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\animations\test-dev_uav0000355_00001_v_v5_snapshot.png` (frame 125) | Frame chosen | Overlay still uses working words; a paper redraw may follow |

The notebook that draws Fig. 5, 6 and 7: `uav_figures_redo_v2.ipynb` (next to this file in GitHub).

## Captions of the updated figures

### Fig. 5
File: `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\figures\fig2_metric_scale_v2.pdf`

**Fig. 5.** Ground truth / prediction (ground-truth depth divided by predicted depth, per image) for each metric depth model on (a) Oblique (1,201 images) and (b) Decoupled (4,625 images), on a logarithmic scale. Each box shows the middle half of the images, the black line the median and the whiskers the spread of the remaining images (up to 1.5 box heights); the dashed line at 1 marks correct metres. Models are in the same order in both panels; "(with camera)" marks models given the camera parameters, and VDA Metric was run on 100 images only. Only MoGe-2-Aerial lies on the line; models trained on ground-level imagery predict UAV scenes systematically too close.

### Fig. 6
File: `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\figures\fig_depth_weight_val_v2.pdf`

**Fig. 6.** Effect of the depth weight λ on the VisDrone validation videos: HOTA with global motion compensation (GMC) (a) and without GMC (b), and identity (ID) switches with GMC (c) and without GMC (d). Coloured lines: depth cost term and depth for close matches (τ = 0.1 or 0.2, the depth difference regarded as entirely different); dashed line: tracker without depth. With GMC, more weight on depth lowered HOTA and added ID switches; without GMC, depth for close matches gave a small, consistent gain.

### Fig. 7
File: `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\figures\fig_gate_vs_range_v2.pdf`

**Fig. 7.** False alarms removed (%) against real conflicts lost (%) for three filters: the depth gate (UniK3D; depth difference of the two objects at closest approach), the range filter (ignores events with an object beyond 60 m; MoGe-2-Aerial depth) and the size filter (ignores objects smaller than 30 pixels; no depth). (a) Validation videos, on which each setting was tuned; (b) test videos (VisDrone test-development), checked once. Each line joins the settings tried for one filter; rings mark the setting chosen on validation. All audited events are counted, including two-wheeler pairs (37 and 25 real conflicts), so the depth-gate values differ from the vehicle-only values in the text. Points above the dotted line remove a larger share of false alarms than of real conflicts.
