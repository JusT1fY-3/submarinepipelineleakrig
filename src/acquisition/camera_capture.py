"""CCD 相机采集"""
import time
from pathlib import Path
import cv2
import numpy as np
from acquisition.config import CameraConfig


class CameraCapture:
    """CCD 工业相机采集封装"""

    def __init__(self, config: CameraConfig):
        self.config = config
        self._cap: cv2.VideoCapture | None = None
        self._frame_count = 0

    def initialize(self, camera_index: int = 0):
        """初始化相机。

        对工业相机，优先使用厂家 SDK（如 pypylon），
        OpenCV VideoCapture 作为通用后备。
        """
        # 尝试使用 Basler pypylon
        try:
            from pypylon import pylon
            self._backend = "pypylon"
            self._camera = pylon.InstantCamera(pylon.TlFactory.GetInstance().CreateFirstDevice())
            self._camera.Open()
            self._camera.ExposureTime.SetValue(self.config.exposure_time_us)
            self._camera.Gain.SetValue(self.config.gain_db)
            print("[Camera] Initialized via pypylon")
            return
        except ImportError:
            pass

        # 后备：OpenCV VideoCapture
        self._backend = "opencv"
        self._cap = cv2.VideoCapture(camera_index)
        if not self._cap.isOpened():
            raise RuntimeError(f"Cannot open camera index {camera_index}")
        print(f"[Camera] Initialized via OpenCV (index {camera_index})")

    def capture_frame(self) -> np.ndarray:
        """抓取单帧图像（灰度）"""
        if self._backend == "pypylon":
            grab_result = self._camera.RetrieveResult(5000, pylon.TimeoutHandling_ThrowException)
            if grab_result.GrabSucceeded():
                img = grab_result.Array
                grab_result.Release()
                if len(img.shape) == 3:
                    img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                return img
            else:
                grab_result.Release()
                raise RuntimeError("Camera grab failed")
        else:
            ret, frame = self._cap.read()
            if not ret:
                raise RuntimeError("Camera read failed")
            return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    def save_frame(self, img: np.ndarray, filepath: Path):
        """保存单帧为 TIFF"""
        cv2.imwrite(str(filepath), img)

    def stop(self):
        """释放相机资源"""
        if self._backend == "pypylon":
            self._camera.Close()
        elif self._cap:
            self._cap.release()
        print("[Camera] Released")
