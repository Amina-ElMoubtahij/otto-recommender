"""Chargement de config.yaml.

Usage :
    from src.config import load_config
    cfg = load_config()
    print(cfg["lightgbm"]["n_estimators"])
"""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def load_config(path=None):
    path = Path(path) if path else ROOT / "config.yaml"
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


if __name__ == "__main__":
    import json
    print(json.dumps(load_config(), indent=2, ensure_ascii=False))
