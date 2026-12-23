"""The AI golden-path devfile runs the current TensorFlow release (#3601).

2.15.0 was from 2023. 2.22.1-gpu-jupyter was the newest TensorFlow GPU Jupyter tag on Docker Hub on 23 Dec 2026.
"""

import re
from pathlib import Path

DEVFILE = Path(__file__).resolve().parents[2] / "platform" / "devfiles" / "goldenpath-ai.yaml"


def test_the_ai_devfile_runs_tensorflow_2_22_1() -> None:
    images = re.findall(r"^\s*image:\s*(\S+)", DEVFILE.read_text(), re.MULTILINE)
    assert "tensorflow/tensorflow:2.22.1-gpu-jupyter" in images
    assert not [i for i in images if i.startswith("tensorflow/") and "2.22.1" not in i], images
