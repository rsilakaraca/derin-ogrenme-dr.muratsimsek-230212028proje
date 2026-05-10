"""
LiDARGuard AI - application entry point.

Usage
-----
    python main.py
    python main.py --config configs/default.yaml
    python main.py --no-viewer            # disable Open3D window
    python main.py --backend ground_truth # force ground-truth replay

The script:

1. Parses command-line arguments,
2. Loads YAML config (with overrides),
3. Configures logging,
4. Locates the nuScenes dataset on disk,
5. Boots the Open3D viewer thread,
6. Builds and shows the PyQt5 main window.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Make sure local packages are importable when launched from the repo root.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PyQt5 import QtCore, QtWidgets  # noqa: E402

from utils import (  # noqa: E402
    Config,
    ProjectPaths,
    configure_logging,
    get_logger,
    load_config,
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="LiDARGuardAI",
        description="Real-Time 3D Object Detection and Collision Warning "
                    "System Using LiDAR Point Clouds",
    )
    p.add_argument("--config", default="configs/default.yaml",
                   help="Path to the YAML configuration file.")
    p.add_argument("--override", action="append", default=[],
                   help="Additional YAML files merged on top of --config.")
    p.add_argument("--backend", choices=["auto", "mmdet3d", "ground_truth"],
                   help="Override detector backend.")
    p.add_argument("--dataset-root", help="Override dataset root.")
    p.add_argument("--no-viewer", action="store_true",
                   help="Disable the Open3D 3D viewer (GUI only).")
    p.add_argument("--log-level", default=None,
                   help="Override logging level (DEBUG, INFO, WARNING, ERROR).")
    return p.parse_args()


def apply_cli_overrides(cfg: Config, args: argparse.Namespace) -> None:
    if args.backend:
        cfg.detector.backend = args.backend
    if args.dataset_root:
        cfg.dataset.root = args.dataset_root
    if args.log_level:
        cfg.logging.level = args.log_level.upper()


def main() -> int:
    args = parse_args()
    paths = ProjectPaths.discover(Path(__file__))

    cfg_path = paths.resolve(args.config)
    cfg = load_config(cfg_path, overrides=[paths.resolve(o) for o in args.override])
    apply_cli_overrides(cfg, args)

    configure_logging(
        log_dir=paths.logs,
        file_name=cfg.logging.file_name,
        level=cfg.logging.level,
        console=bool(cfg.logging.console),
    )
    log = get_logger("lidarguard.main")
    log.info("================================================================")
    log.info(" %s v%s - %s", cfg.app.name, cfg.app.version, cfg.app.tagline)
    log.info("================================================================")
    log.info("Project root: %s", paths.root)

    # ---- Locate dataset ------------------------------------------------
    dataset_root = paths.find_dataset(cfg.dataset.root)
    if dataset_root is None:
        log.error("Could not locate the nuScenes dataset.")
        log.error("Searched relative to: %s", paths.root)
        log.error("Expected directories such as 'data/nuscenes/v1.0-mini'.")
        return 2
    log.info("Dataset detected at: %s", dataset_root)

    # ---- Heavy imports moved here so --help is fast --------------------
    from dataset.nuscenes_loader import NuScenesLoader
    from gui.main_window import LiDARGuardWindow
    from gui.theme import apply_dark_theme
    from visualization.open3d_visualizer import Open3DVisualizer

    loader = NuScenesLoader(
        dataroot=dataset_root,
        version=cfg.dataset.version,
        verbose=False,
    )

    # ---- Open3D viewer (optional) --------------------------------------
    viewer = None
    if not args.no_viewer:
        try:
            viewer = Open3DVisualizer(cfg.visualization)
            viewer.start()
        except Exception as exc:  # pragma: no cover
            log.warning("Could not start Open3D viewer: %s", exc)
            viewer = None

    # ---- Qt application ------------------------------------------------
    QtCore.QCoreApplication.setApplicationName(cfg.app.name)
    QtCore.QCoreApplication.setOrganizationName("LiDARGuard")

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    apply_dark_theme(app)

    window = LiDARGuardWindow(
        cfg=cfg,
        project_root=paths.root,
        loader=loader,
        visualizer=viewer,
    )
    window.show()

    rc = app.exec_()

    if viewer is not None:
        viewer.stop()
    log.info("Goodbye.")
    return rc


if __name__ == "__main__":
    sys.exit(main())
