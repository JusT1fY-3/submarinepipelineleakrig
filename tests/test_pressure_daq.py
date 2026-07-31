"""压力采集模块测试（不含实际硬件——仅测数据流）"""
import tempfile
from pathlib import Path
from acquisition.config import DAQConfig
from acquisition.pressure_daq import PressureDAQ


def test_pressure_daq_save_csv():
    config = DAQConfig()
    daq = PressureDAQ(config)

    sample_data = [
        {"timestamp_s": 0.0, "p_env_mpa": 1.0, "p_pipe_mpa": 1.5, "delta_p_mpa": 0.5},
        {"timestamp_s": 1.0, "p_env_mpa": 1.0, "p_pipe_mpa": 1.6, "delta_p_mpa": 0.6},
    ]

    with tempfile.TemporaryDirectory() as tmp:
        csv_path = Path(tmp) / "test.csv"
        daq.save_csv(sample_data, csv_path)

        assert csv_path.exists()
        content = csv_path.read_text()
        assert "timestamp_s" in content
        assert "0.5" in content


def test_pressure_daq_config_defaults():
    config = DAQConfig()
    assert config.device_type == "labjack_t4"
    assert config.sample_rate_hz == 1.0
