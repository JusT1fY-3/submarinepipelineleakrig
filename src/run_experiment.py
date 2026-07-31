"""实验运行入口脚本"""
import argparse
from pathlib import Path
from acquisition.config import ExperimentConfig, DAQConfig, CameraConfig
from acquisition.pressure_daq import PressureDAQ
from acquisition.camera_capture import CameraCapture
from acquisition.sync_collector import SyncCollector
from acquisition.metadata import create_metadata


def main():
    parser = argparse.ArgumentParser(description="海底埋地管道油泄漏实验采集程序")
    parser.add_argument("--duration", type=float, required=True, help="实验时长（分钟）")
    parser.add_argument("--interval", type=float, default=5.0, help="图像采集间隔（秒）")
    parser.add_argument("--output", type=Path, default=Path("D:/experiments"), help="数据输出根目录")
    parser.add_argument("--orifice", type=float, required=True, help="喷孔内径（mm）")
    parser.add_argument("--oil-type", type=str, default="5#白油+苏丹红III", help="油品类型")
    parser.add_argument("--target-pressure", type=float, required=True, help="目标环境围压（MPa）")
    parser.add_argument("--injection-mode", type=str, choices=["constant_dp", "constant_flow"], required=True)
    parser.add_argument("--injection-value", type=float, required=True, help="恒压差(MPa)或恒流量(mL/min)")
    parser.add_argument("--notes", type=str, default="", help="实验备注")

    args = parser.parse_args()

    # 构建配置
    camera_cfg = CameraConfig(capture_interval_s=args.interval)
    daq_cfg = DAQConfig()
    exp_cfg = ExperimentConfig(output_root=args.output, daq=daq_cfg, camera=camera_cfg)

    # 初始化硬件
    daq = PressureDAQ(daq_cfg)
    camera = CameraCapture(camera_cfg)
    camera.initialize()

    # 运行采集
    collector = SyncCollector(exp_cfg, daq, camera)
    try:
        exp_dir = collector.run(duration_min=args.duration)

        # 写入元数据
        create_metadata(exp_dir, {
            "orifice_diameter_mm": args.orifice,
            "oil_type": args.oil_type,
            "target_env_pressure_mpa": args.target_pressure,
            "injection_mode": args.injection_mode,
            "injection_value": args.injection_value,
            "capture_interval_s": args.interval,
            "duration_min": args.duration,
            "notes": args.notes,
        })

        print(f"[Done] Experiment data saved to: {exp_dir}")
    finally:
        camera.stop()


if __name__ == "__main__":
    main()
