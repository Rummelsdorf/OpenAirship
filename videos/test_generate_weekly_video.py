"""Tests for the media-fill planning in generate_weekly_video.py."""
import importlib.util
import pathlib

import pytest

SPEC = importlib.util.spec_from_file_location(
    "generate_weekly_video",
    pathlib.Path(__file__).with_name("generate_weekly_video.py"),
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


@pytest.mark.parametrize(
    ("available", "needed", "loops", "stretch"),
    [
        # Source longer than the scene: one pass, no stretch, trimmed later.
        (60.0, 50.5, 1, 1.0),
        # Slightly short: one loop, gentle slow-motion.
        (30.0, 45.2, 1, pytest.approx(45.2 / 30.0)),
        # Moderately short: two loops, near-natural speed.
        (25.0, 45.5, 2, 1.0),
        # Very short: enough loops that each is at most 1.6x slowed.
        (20.0, 72.5, 3, pytest.approx(72.5 / 60.0)),
        # Degenerate input.
        (0.0, 30.0, 1, 1.0),
    ],
)
def test_video_fill_plan(available, needed, loops, stretch):
    got_loops, got_stretch = MODULE.video_fill_plan(available, needed)
    assert got_loops == loops
    assert got_stretch == stretch


def test_video_fill_plan_never_speeds_up():
    # A source longer than the scene plays at normal speed (trimmed later).
    _, stretch = MODULE.video_fill_plan(60.0, 30.0)
    assert stretch == 1.0


def test_video_fill_plan_stretch_cap():
    # Many loops are allowed, but per-loop stretch never exceeds the cap.
    for available, needed in [(5.0, 120.0), (12.0, 90.0), (33.0, 34.0)]:
        loops, stretch = MODULE.video_fill_plan(available, needed, max_stretch=1.6)
        assert stretch <= 1.6 + 1e-9
        assert loops * available * stretch >= needed - 1e-9
