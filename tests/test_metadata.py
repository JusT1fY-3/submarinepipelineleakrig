"""metadata 模块测试"""
import tempfile
import json
from pathlib import Path
from acquisition.metadata import create_metadata


def test_create_metadata_writes_file():
    with tempfile.TemporaryDirectory() as tmp:
        exp_dir = Path(tmp)
        params = {"orifice_diameter_mm": 0.5, "test": True}
        filepath = create_metadata(exp_dir, params)

        assert filepath.exists()
        assert filepath.suffix == ".txt"

        with open(filepath) as f:
            data = json.load(f)
        assert "experiment_time" in data
        assert data["parameters"]["orifice_diameter_mm"] == 0.5
        assert data["parameters"]["test"] is True
