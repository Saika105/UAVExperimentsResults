# How close are the best models to the ground truth? (generated 2026-10-27 15:50:34)

Metric models, photo-only versions, metres as predicted unless stated; computed on the 256 px saved predictions and ground truth; images with >= 10% valid ground truth.

## A. Accuracy by ground-truth distance

AbsRel = typical relative miss; MAE = average miss in metres.

| Model | Subset | Band | pixels (256 px) | AbsRel | MAE (m) | δ1 |
|---|---|---|---|---|---|---|
| MoGe-2-Aerial | oblique | 0–50 m | 4369025 | 0.203 | 7.318 | 69.5% |
| MoGe-2-Aerial | oblique | 50–100 m | 9826341 | 0.146 | 11.686 | 76.8% |
| MoGe-2-Aerial | oblique | 100–150 m | 12536122 | 0.118 | 14.393 | 85.4% |
| MoGe-2-Aerial | oblique | 150–200 m | 9457279 | 0.126 | 21.950 | 83.9% |
| MoGe-2-Aerial | oblique | 200–300 m | 5297757 | 0.112 | 26.250 | 89.3% |
| MoGe-2-Aerial | oblique | 300–1000 m | 1577125 | 0.122 | 44.824 | 84.1% |
| MoGe-2-Aerial | decoupled | 0–50 m | 4658570 | 0.145 | 6.106 | 81.2% |
| MoGe-2-Aerial | decoupled | 50–100 m | 78115185 | 0.134 | 11.018 | 83.7% |
| MoGe-2-Aerial | decoupled | 100–150 m | 90477315 | 0.124 | 15.282 | 85.6% |
| MoGe-2-Aerial | decoupled | 150–200 m | 19917930 | 0.116 | 19.610 | 86.2% |
| MoGe-2-Aerial | decoupled | 200–300 m | 6864454 | 0.119 | 27.613 | 84.9% |
| MoGe-2-Aerial | decoupled | 300–1000 m | 459462 | 0.139 | 44.818 | 85.6% |
| UniK3D | oblique | 0–50 m | 4369196 | 0.227 | 8.175 | 66.8% |
| UniK3D | oblique | 50–100 m | 9826873 | 0.225 | 17.939 | 54.7% |
| UniK3D | oblique | 100–150 m | 12541141 | 0.234 | 29.305 | 57.6% |
| UniK3D | oblique | 150–200 m | 9471158 | 0.338 | 58.646 | 24.0% |
| UniK3D | oblique | 200–300 m | 5302939 | 0.331 | 78.392 | 21.6% |
| UniK3D | oblique | 300–1000 m | 1578851 | 0.360 | 130.373 | 14.1% |
| UniK3D | decoupled | 0–50 m | 4658570 | 0.151 | 6.396 | 69.1% |
| UniK3D | decoupled | 50–100 m | 78147842 | 0.171 | 13.999 | 65.1% |
| UniK3D | decoupled | 100–150 m | 90478804 | 0.201 | 24.771 | 50.3% |
| UniK3D | decoupled | 150–200 m | 19918657 | 0.210 | 35.463 | 42.5% |
| UniK3D | decoupled | 200–300 m | 6864837 | 0.213 | 49.044 | 39.7% |
| UniK3D | decoupled | 300–1000 m | 459463 | 0.191 | 61.358 | 48.1% |
| UniDepth V2 | oblique | 0–50 m | 4369196 | 0.237 | 8.509 | 67.4% |
| UniDepth V2 | oblique | 50–100 m | 9826873 | 0.257 | 20.470 | 43.6% |
| UniDepth V2 | oblique | 100–150 m | 12541141 | 0.290 | 36.152 | 41.7% |
| UniDepth V2 | oblique | 150–200 m | 9471158 | 0.385 | 66.769 | 18.9% |
| UniDepth V2 | oblique | 200–300 m | 5302939 | 0.363 | 86.053 | 15.0% |
| UniDepth V2 | oblique | 300–1000 m | 1578851 | 0.389 | 140.815 | 5.4% |
| UniDepth V2 | decoupled | 0–50 m | 4658570 | 0.157 | 6.695 | 66.6% |
| UniDepth V2 | decoupled | 50–100 m | 78147842 | 0.208 | 16.997 | 50.0% |
| UniDepth V2 | decoupled | 100–150 m | 90478804 | 0.238 | 29.325 | 36.0% |
| UniDepth V2 | decoupled | 150–200 m | 19918657 | 0.235 | 39.746 | 31.8% |
| UniDepth V2 | decoupled | 200–300 m | 6864837 | 0.237 | 54.653 | 27.8% |
| UniDepth V2 | decoupled | 300–1000 m | 459463 | 0.221 | 71.031 | 39.1% |
| MoGe-2 | oblique | 0–50 m | 4364193 | 0.137 | 5.264 | 75.2% |
| MoGe-2 | oblique | 50–100 m | 9826341 | 0.509 | 40.401 | 5.0% |
| MoGe-2 | oblique | 100–150 m | 12535264 | 0.527 | 64.871 | 2.9% |
| MoGe-2 | oblique | 150–200 m | 9446309 | 0.527 | 91.536 | 3.4% |
| MoGe-2 | oblique | 200–300 m | 5285464 | 0.528 | 125.657 | 3.9% |
| MoGe-2 | oblique | 300–1000 m | 1577463 | 0.577 | 208.348 | 2.9% |
| MoGe-2 | decoupled | 0–50 m | 4658570 | 0.192 | 8.259 | 58.5% |
| MoGe-2 | decoupled | 50–100 m | 78113461 | 0.341 | 28.328 | 31.2% |
| MoGe-2 | decoupled | 100–150 m | 90477626 | 0.396 | 49.074 | 20.0% |
| MoGe-2 | decoupled | 150–200 m | 19918198 | 0.387 | 65.500 | 22.3% |
| MoGe-2 | decoupled | 200–300 m | 6864410 | 0.427 | 98.898 | 11.6% |
| MoGe-2 | decoupled | 300–1000 m | 459462 | 0.471 | 151.702 | 3.1% |

## B. Direction of the errors (share of pixels)

Too close = predicted nearer than the ground truth.

| Model | Subset | > 10% too close | > 10% too far | > 25% too close | > 25% too far | median pred / GT |
|---|---|---|---|---|---|---|
| MoGe-2-Aerial | oblique | 26.7% | 20.1% | 12.0% | 6.1% | 0.983 |
| MoGe-2-Aerial | decoupled | 27.5% | 23.8% | 8.4% | 6.9% | 0.983 |
| UniK3D | oblique | 70.8% | 9.0% | 52.0% | 3.5% | 0.787 |
| UniK3D | decoupled | 79.8% | 2.5% | 44.4% | 0.3% | 0.814 |
| UniDepth V2 | oblique | 77.9% | 9.0% | 61.0% | 3.9% | 0.741 |
| UniDepth V2 | decoupled | 87.6% | 0.6% | 58.5% | 0.0% | 0.777 |
| MoGe-2 | oblique | 94.2% | 0.6% | 88.9% | 0.1% | 0.479 |
| MoGe-2 | decoupled | 88.5% | 1.1% | 74.7% | 0.1% | 0.664 |

## C. Can calibration close the gap?

Fixed scale = one number learned on the other subset (what a one-off calibration could do in practice); perfect scale / scale + shift per image need the ground truth of that very image (impossible in use).

| Model | Subset | raw (as used) | one fixed scale from the other subset | fixed scale learned | perfect scale per image (needs GT) | perfect scale + shift per image (needs GT) |
|---|---|---|---|---|---|---|
| MoGe-2-Aerial | oblique | 0.124 | 0.124 | 1.014 | 0.035 | 0.030 |
| MoGe-2-Aerial | decoupled | 0.127 | 0.130 | 1.022 | 0.023 | 0.016 |
| UniK3D | oblique | 0.247 | 0.208 | 1.228 | 0.038 | 0.032 |
| UniK3D | decoupled | 0.190 | 0.104 | 1.216 | 0.025 | 0.017 |
| UniDepth V2 | oblique | 0.287 | 0.226 | 1.284 | 0.038 | 0.033 |
| UniDepth V2 | decoupled | 0.225 | 0.112 | 1.302 | 0.027 | 0.018 |
| MoGe-2 | oblique | 0.481 | 0.310 | 1.502 | 0.042 | 0.035 |
| MoGe-2 | decoupled | 0.370 | 0.481 | 2.041 | 0.025 | 0.017 |
