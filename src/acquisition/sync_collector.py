"""同步采集控制器"""
from __future__ import annotations
import time
from pathlib import Path
from datetime import datetime
from acquisition.config import ExperimentConfig
from acquisition.pressure_daq import PressureDAQ
from acquisition.camera_capture import CameraCapture


class SyncCollector:
    """协调压力采集和图像采集，以时间戳对齐"""

    def __init__(self, config: ExperimentConfig, pressure_daq: PressureDAQ, camera: CameraCapture):
        self.config = config
        self.daq = pressure_daq
        self.camera = camera
        self._exp_dir: Path | None = None

    def _create_exp_dir(self) -> Path:
        """创建实验输出目录"""
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        exp_dir = self.config.output_root / f"experiment_{timestamp}"
        (exp_dir / "images").mkdir(parents=True, exist_ok=True)
        return exp_dir

    def run(self, duration_min: float) -> Path:
        """运行实验，持续 duration_min 分钟"""
        self._exp_dir = self._create_exp_dir()
        print(f"[Experiment] Output dir: {self._exp_dir}")

        self.daq.start()
        interval = self.config.camera.capture_interval_s
        end_time = time.time() + duration_min * 60
        frame_count = 0

        print(f"[Experiment] Running for {duration_min} min, "
              f"capture every {interval}s...")

        try:
            while time.time() < end_time:
                t0 = time.time()
                # 抓取一帧
                try:
                    img = self.camera.capture_frame()
                    img_path = self._exp_dir / "images" / f"frame_{frame_count:05d}.tiff"
                    self.camera.save_frame(img, img_path)
                    frame_count += 1
                except Exception as e:
                    print(f"[Warning] Frame {frame_count} capture error: {e}")

                # 按间隔等待
                elapsed = time.time() - t0
                time.sleep(max(0, interval - elapsed))

            print(f"[Experiment] Captured {frame_count} frames")
        finally:
            # 确保压力数据在异常时也能被保存
            pressure_data = self.daq.stop()
            self.daq.save_csv(pressure_data, self._exp_dir / "pressure.csv")

        return self._exp_dir
