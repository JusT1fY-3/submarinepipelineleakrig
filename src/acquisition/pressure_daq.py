"""压力数据采集（DAQ）"""
import time
import csv
from pathlib import Path
from threading import Thread, Event
from collections import deque
from acquisition.config import DAQConfig


class PressureDAQ:
    """通过 DAQ 模块读取两路压力传感器"""

    def __init__(self, config: DAQConfig):
        self.config = config
        self._stop_event = Event()
        self._thread: Thread | None = None
        self._buffer: deque = deque()
        self._start_time: float | None = None

    def _read_raw_pressures(self) -> tuple[float, float]:
        """读取两路压力原始值（V 或 mA），转换为 MPa。

        根据 device_type 调用不同的硬件驱动。
        此处以 LabJack T4 为例实现骨架——实际使用时替换为对应驱动。
        """
        if self.config.device_type == "labjack_t4":
            try:
                from labjack import ljm
                _has_labjack = True
            except ImportError:
                _has_labjack = False
            # handle = ljm.openS("T4", "USB", "ANY") if _has_labjack else None
            # v_env = ljm.eReadName(handle, self.config.channel_env_pressure)
            # v_pipe = ljm.eReadName(handle, self.config.channel_pipe_pressure)
            # 此处返回模拟值作为占位（硬件未连接时）
            v_env, v_pipe = 0.0, 0.0
        elif self.config.device_type == "ni_usb6001":
            try:
                import nidaqmx
                _has_nidaqmx = True
            except ImportError:
                _has_nidaqmx = False
            # 使用 nidaqmx 读取模拟输入通道
            v_env, v_pipe = 0.0, 0.0
        else:
            raise ValueError(f"Unknown device type: {self.config.device_type}")

        # 将电压转换为 MPa (根据传感器量程和输出范围换算)
        # 假设传感器输出 0~5V 对应 0~5 MPa
        p_env = v_env  # TODO: 替换为实际标定系数
        p_pipe = v_pipe  # TODO: 替换为实际标定系数
        return p_env, p_pipe

    def _acquire_loop(self):
        """后台采集线程"""
        while not self._stop_event.is_set():
            elapsed = time.time() - self._start_time
            p_env, p_pipe = self._read_raw_pressures()
            self._buffer.append({
                "timestamp_s": round(elapsed, 3),
                "p_env_mpa": round(p_env, 4),
                "p_pipe_mpa": round(p_pipe, 4),
                "delta_p_mpa": round(p_pipe - p_env, 4),
            })
            time.sleep(1.0 / self.config.sample_rate_hz)

    def start(self):
        """启动后台压力采集"""
        self._start_time = time.time()
        self._stop_event.clear()
        self._thread = Thread(target=self._acquire_loop, daemon=True)
        self._thread.start()

    def stop(self) -> list[dict]:
        """停止采集并返回缓冲数据"""
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5.0)
        return list(self._buffer)

    def read_pressure(self) -> dict:
        """单次读取（用于非连续采集场景）"""
        p_env, p_pipe = self._read_raw_pressures()
        return {
            "p_env_mpa": round(p_env, 4),
            "p_pipe_mpa": round(p_pipe, 4),
            "delta_p_mpa": round(p_pipe - p_env, 4),
        }

    def save_csv(self, data: list[dict], filepath: Path):
        """将压力数据保存为 CSV"""
        with open(filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["timestamp_s", "p_env_mpa", "p_pipe_mpa", "delta_p_mpa"])
            writer.writeheader()
            writer.writerows(data)
