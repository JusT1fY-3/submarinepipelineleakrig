"""数据采集配置"""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class DAQConfig:
    """DAQ 模块配置"""
    device_type: str = "labjack_t4"  # "labjack_t4" or "ni_usb6001"
    channel_env_pressure: str = "AIN0"  # 箱体压力通道
    channel_pipe_pressure: str = "AIN1"  # 管路压力通道
    sample_rate_hz: float = 1.0  # 压力采样率（Hz）


@dataclass
class CameraConfig:
    """CCD 相机配置"""
    exposure_time_us: int = 10000
    gain_db: float = 0.0
    capture_interval_s: float = 5.0  # 抓拍间隔（秒）
    device_serial: str | None = None  # 筛选特定相机序列号；None 则使用第一个设备


@dataclass
class ExperimentConfig:
    """实验配置"""
    output_root: Path = Path("D:/experiments")  # 实验数据根目录
    daq: DAQConfig = field(default_factory=DAQConfig)
    camera: CameraConfig = field(default_factory=CameraConfig)
