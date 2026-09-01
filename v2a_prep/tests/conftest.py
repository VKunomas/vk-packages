"""Skip live ffmpeg tests unless --run-ffmpeg is passed."""

from __future__ import annotations

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--run-ffmpeg",
        action="store_true",
        default=False,
        help="Run v2a_prep tests that need ffmpeg/ffprobe on PATH",
    )


def pytest_collection_modifyitems(
    config: pytest.Config,
    items: list[pytest.Item],
) -> None:
    if config.getoption("--run-ffmpeg"):
        return
    skip_ffmpeg = pytest.mark.skip(reason="optional ffmpeg smoke; pass --run-ffmpeg")
    for item in items:
        if "ffmpeg" in item.keywords:
            item.add_marker(skip_ffmpeg)
