"""Session fixture: generate the synthetic data once, shared by calibration/privacy tests."""
from __future__ import annotations

import pytest

from src.generate.generate import generate_all


@pytest.fixture(scope="session")
def generated_data(tmp_path_factory) -> str:
    """Generate the full dataset into a temp dir (R12: generate once per session)."""
    tmp = tmp_path_factory.mktemp("data")
    generate_all(data_dir=tmp)
    return tmp
