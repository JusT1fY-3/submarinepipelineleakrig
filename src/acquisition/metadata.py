"""实验元数据记录"""
import json
from pathlib import Path
from datetime import datetime


def create_metadata(exp_dir: Path, params: dict) -> Path:
    """将实验参数写入 metadata.txt"""
    content = {
        "experiment_time": datetime.now().isoformat(),
        "parameters": params,
    }
    filepath = exp_dir / "metadata.txt"
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(content, f, indent=2, ensure_ascii=False)
    return filepath
