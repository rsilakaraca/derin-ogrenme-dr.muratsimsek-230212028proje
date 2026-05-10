# LiDARGuard AI

> **Real-Time 3D Object Detection and Collision Warning System Using LiDAR Point Clouds**

**⚠️ ÖNEMLİ: VERİ SETİ HAKKINDA NOT**
> Projenin ana veri seti (3D Point Cloud - 5 GB) ve eğitilmiş model ağırlıkları, GitHub'ın dosya boyutu sınırları nedeniyle Hugging Face üzerinde host edilmektedir.
> 
> **Projeyi çalıştırmak için:**
> 1. https://drive.google.com/drive/folders/1K5-yXrIvu7-PV3iI5un0MUwyBgisgHlH?usp=sharing       adresine gidin.
> 2. Veri dosyalarını indirin.
> 3. İndirdiğiniz dosyaları proje ana dizinindeki `data/` klasörünün içine yerleştirin.
> 4. Ardından `main.py` dosyasını çalıştırın.
>
> A Tesla / Waymo-style perception prototype built on the nuScenes dataset,
> PointPillars (MMDetection3D), Open3D and PyQt5.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.x-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Open3D](https://img.shields.io/badge/Open3D-0.17+-1F6FEB)](http://www.open3d.org/)
[![PyQt5](https://img.shields.io/badge/PyQt-5.15-41CD52)](https://www.riverbankcomputing.com/software/pyqt/)
[![nuScenes](https://img.shields.io/badge/Dataset-nuScenes%20v1.0--mini-9b59b6)](https://www.nuscenes.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](#license)

---

## Overview

LiDARGuard AI is a complete, end-to-end **3D perception** system for
autonomous-driving research. Given a LiDAR sweep from the
[nuScenes](https://www.nuscenes.org/) dataset, it:

1. parses the point cloud,
2. runs **PointPillars** (pretrained, via MMDetection3D) to produce
   oriented 3D bounding boxes,
3. estimates the distance of every object from the ego vehicle,
4. classifies each one as **SAFE / WARNING / DANGER**,
5. renders the scene in real time inside a custom **Open3D** viewer,
6. drives a futuristic **PyQt5** dashboard with FPS, latency,
   per-class statistics, a live collision banner and a runtime log.

The architecture is intentionally modular - detector backends are
pluggable, the Open3D viewer runs on its own thread, the
perception pipeline is decoupled from the GUI, and every parameter
is centralised in a single YAML file.

---

## Highlights

- **Production-grade architecture** - clean separation between
  dataset / detection / visualisation / GUI; every module is
  independently testable.
- **Two detector backends** - a real **PointPillars** model from
  MMDetection3D, and a graceful **ground-truth replay** fallback
  so the demo runs anywhere even without a built `mmdet3d`.
- **Threaded perception loop** - inference and 3D rendering run
  on dedicated threads, the Qt GUI never blocks.
- **Futuristic dark UI** - Tesla-style dashboard with a glowing
  collision banner, KPI tiles, sortable object table and a live,
  colourised log console.
- **Configuration-first** - every threshold, colour and path is
  in `configs/default.yaml`, overridable from the CLI.
- **Tested** - PyTest suite covers geometry, configuration and
  collision logic.

---

## Demo

### 3D LiDAR Viewer - Turbo height colormap

The point cloud is coloured by Z (height) using a **perceptually uniform
turbo colormap**, modulated by LiDAR intensity. Trees, lamp posts and
building tops light up red/orange, the road surface stays blue/purple,
and the entire scan pattern of the rotating LiDAR is unmistakable.
Bounding boxes are drawn in **green / yellow / red** by collision risk;
the red and yellow concentric rings are the **DANGER** (7 m) and
**WARNING** (15 m) thresholds.

![3D viewer - turbo height colormap](docs/screenshots/viewer_turbo.png)

### Top-down BEV (Bird's Eye View)

Press **T** in the 3D window to switch to the top-down preset. The
ego vehicle sits at the centre, range rings show the collision policy,
and parked cars / pedestrians are picked out by yellow / red boxes.
Notice the perfect circular LiDAR scan pattern on the ground.

![Top-down BEV](docs/screenshots/viewer_top.png)

### Distance colour mode

Press **C** to cycle through colour modes. The distance mode encodes
range from the ego vehicle (close = warm yellow, far = cool purple) -
extremely useful for judging collision distance at a glance.

![Distance colour mode](docs/screenshots/viewer_distance.png)

### PyQt5 Dashboard

The Tesla-style dark dashboard with KPI tiles, a glowing collision
banner, a sortable risk-coloured object table and a live runtime log.

![PyQt5 dashboard](docs/screenshots/dashboard_mock.png)

> All four images were produced by the
> [`scripts/render_screenshots.py`](scripts/render_screenshots.py)
> utility - run it any time to regenerate them.

---

## Architecture

```
+---------------------+      +-----------------+      +------------------+
| nuScenes mini disk  | ---> |  NuScenesLoader | ---> |    PointCloud    |
+---------------------+      +-----------------+      +---------+--------+
                                                                |
                                                                v
                              +---------------------+   +------------------+
                              |   Detector backend  |   |  GT (replay)     |
                              | PointPillars(mmdet) |<--| ground_truth     |
                              +----------+----------+   +------------------+
                                         |
                                         v
                              +-------------------------+
                              |  CollisionAnalyzer      |
                              |  (SAFE / WARN / DANGER) |
                              +-----+-----------+-------+
                                    |           |
            +------------------------+           +-------------------+
            v                                                       v
+---------------------------+                              +---------------------+
|   Open3DVisualizer (3D)   |                              |  PyQt5 MainWindow   |
|   - point cloud           |                              |  - banner / KPIs    |
|   - oriented bboxes       |                              |  - object table     |
|   - ego marker / grid     |                              |  - log console      |
+---------------------------+                              +---------------------+
```

A more detailed module map is in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Project Layout

```
LiDARGuardAI/
├── main.py                         # entry point
├── requirements.txt
├── README.md
├── configs/
│   └── default.yaml                # single source of truth
├── data/
│   └── nuscenes/                   # extracted v1.0-mini lives here
├── dataset/
│   ├── nuscenes_loader.py
│   └── point_cloud.py
├── detection/
│   ├── base_detector.py
│   ├── ground_truth_detector.py
│   ├── pointpillars_detector.py
│   ├── factory.py
│   ├── collision.py
│   ├── pipeline.py
│   └── box3d.py
├── visualization/
│   ├── open3d_visualizer.py
│   ├── geometry.py
│   └── colors.py
├── gui/
│   ├── main_window.py
│   ├── theme.py
│   └── widgets/
│       ├── stat_card.py
│       ├── warning_banner.py
│       ├── object_table.py
│       └── log_console.py
├── models/
│   └── pointpillars/               # drop checkpoint + config here
├── utils/
│   ├── config.py
│   ├── logger.py
│   ├── timer.py
│   └── paths.py
├── scripts/
│   └── verify_dataset.py
├── docs/
│   ├── ARCHITECTURE.md
│   └── POINTPILLARS.md
├── logs/
├── outputs/
└── tests/
    ├── test_box3d.py
    ├── test_collision.py
    ├── test_config.py
    └── test_point_cloud.py
```

---

## Setup

### 1. Python environment

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Dataset

The repo ships with the nuScenes **v1.0-mini** archive. Extract it
into `data/nuscenes/` so the directory looks like:

```
data/nuscenes/
├── maps/
├── samples/
├── sweeps/
└── v1.0-mini/
```

You can verify the install with:

```bash
python scripts/verify_dataset.py
```

### 3. (Optional) PointPillars weights

The `mmdet3d` backend requires:

```
models/pointpillars/
├── hv_pointpillars_secfpn_sbn-all_4x8_2x_nus-3d.py
└── hv_pointpillars_secfpn_sbn-all_4x8_2x_nus-3d.pth
```

Grab them from the
[MMDetection3D model zoo](https://github.com/open-mmlab/mmdetection3d/tree/main/configs/pointpillars).
If they are missing **or** `mmdet3d` is not installed, LiDARGuard
automatically falls back to the ground-truth replay backend so
the demo still runs.

---

## Usage

```bash
# Default run (auto backend, Open3D viewer + PyQt5 GUI)
python main.py

# Force the ground-truth replay backend
python main.py --backend ground_truth

# Run the GUI without the Open3D window
python main.py --no-viewer

# Use a different config and override dataset path
python main.py --config configs/default.yaml --dataset-root D:/data/nuscenes
```

Once the GUI is up:

1. pick a scene from the dropdown,
2. press **LOAD SCENE**,
3. press **START INFERENCE** to stream the whole scene, or
   **STEP** to advance one sample at a time,
4. watch the warning banner change colour as objects approach.

### 3D Viewer Controls

Click on the Open3D window first to give it focus, then:

| Key | Action |
| --- | --- |
| **R** | Reset to follow camera (third-person, behind ego) |
| **F** | Front view (look forward along +X) |
| **T** | Top-down BEV (Bird's Eye View) |
| **S** | Side view |
| **W** | Wide / orbit view (great for exploring the whole 200 m grid) |
| **C** | Cycle point colour mode: hybrid -> height -> intensity -> distance -> solid |
| **M** | Cycle the colormap: turbo -> viridis -> plasma -> inferno -> magma -> jet |
| **V** | Toggle velocity arrows on detected objects |
| **K** | Toggle collision range rings (DANGER / WARNING / 30 / 50 / 80 m) |
| **B** | Toggle thick (extra-bold) bounding boxes |
| **G** | Toggle the ground grid |
| Mouse drag | Orbit |
| Shift + drag | Pan |
| Scroll | Zoom |

The grid is **200 m x 200 m**, fading with distance, so you can fly out
quite far while still keeping a sense of scale.

---

## How It Works

### nuScenes -> PointCloud

`NuScenesLoader` wraps `nuscenes-devkit` and exposes a tiny,
stable API: list scenes, iterate samples, load
`LIDAR_TOP` as an `(N, 5)` float32 array, fetch
ground-truth boxes already transformed into the LiDAR sensor
frame.

### PointPillars

LiDARGuard uses the official **PointPillars** baseline:

1. **Voxelise on the X-Y plane** -> *pillars* (no Z bins).
2. Encode each pillar with a small **PointNet** + max-pool to
   get a `C` -dimensional feature.
3. Scatter the pillar features back into a 2D **pseudo-image**.
4. A 2D **SECOND-FPN** backbone + **SSD head** predicts class
   scores and oriented 3D boxes.

A short standalone explanation lives in
[`docs/POINTPILLARS.md`](docs/POINTPILLARS.md).

### Bird's-Eye View (BEV)

PointPillars is fundamentally a *BEV* detector: by collapsing the
Z axis into pillars, the heavy backbone work is performed on a
top-down image, which is why the model can hit real-time speeds.

### Collision Reasoning

For every detection, LiDARGuard computes the planar (X-Y) distance
from the ego origin to the box centre and applies the policy in
`detection/collision.py`:

| Distance | Risk |
|---|---|
| > 15 m | SAFE (green) |
| 7 m < d <= 15 m | WARNING (yellow) |
| <= 7 m | DANGER (red) |

Static categories (`traffic_cone`, `barrier`) are capped at
`WARNING` unless they are essentially under the bumper, which
matches how production AD stacks treat low-relevance obstacles.

### Real-time loop

```
[load sample] -> [detect] -> [classify risk]
        |              |             |
        |              |             +--> Qt signal -> GUI update
        |              +-----------------> Open3D viewer queue
        +----------------> point cloud cache
```

The pipeline runs in its own thread, so a 100 ms inference call
never freezes the GUI; a smoothed FPS counter feeds the dashboard.

---

## Configuration Cheatsheet

```yaml
# configs/default.yaml (excerpt)
collision:
  safe_distance: 15.0
  warning_distance: 7.0
  sound_alert: false

visualization:
  point_size: 2.0
  background_color: [0.04, 0.05, 0.09]
  risk_colors:
    safe:    [0.20, 0.95, 0.45]
    warning: [1.00, 0.85, 0.10]
    danger:  [1.00, 0.20, 0.25]

detector:
  backend: "auto"       # auto | mmdet3d | ground_truth
  mmdet3d:
    device: "cuda:0"
    score_threshold: 0.30
```

---

## Tests

```bash
pytest -q
```

The suite covers:

- `Box3D` corner geometry and yaw rotations,
- collision policy thresholds and aggregation,
- YAML config attribute access and merging,
- `PointCloud` cropping and downsampling.

---

## Future Improvements

- **Tracking** - attach a multi-object tracker (e.g. AB3DMOT) so
  velocity / TTC become per-object metrics.
- **Camera fusion** - overlay nuScenes camera images and project
  3D boxes back into the image plane.
- **Map-aware risk** - leverage the bundled HD map (drivable
  area, lanes) to filter false-positive warnings.
- **ONNX / TensorRT export** - replace the mmdet3d runtime with a
  TensorRT engine for >100 FPS on the same GPU.
- **Recording** - dump frames + KPIs to `outputs/` for offline
  evaluation.

---

## Acknowledgements

- [nuScenes](https://www.nuscenes.org/) by Motional.
- [MMDetection3D](https://github.com/open-mmlab/mmdetection3d) by
  the OpenMMLab project.
- [Open3D](http://www.open3d.org/), [PyQt5](https://www.riverbankcomputing.com/software/pyqt/),
  [PyTorch](https://pytorch.org/), [OpenCV](https://opencv.org/).
- Lang et al., *PointPillars: Fast Encoders for Object Detection
  from Point Clouds*, CVPR 2019.

## License

Released under the MIT License. The bundled nuScenes data is
distributed under its own
[non-commercial license](https://www.nuscenes.org/terms-of-use).
