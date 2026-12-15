from pathlib import Path
import pytest
from sfm_core import parse_fps, pick_audio, unique_path


def test_parse_fps_decimal_and_ratio():
    assert parse_fps("24") == 24.0
    assert parse_fps("24000/1001") == pytest.approx(23.976023976)


@pytest.mark.parametrize("value", ["0", "abc", "24/0", "-24", "1/2/3"])
def test_parse_fps_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        parse_fps(value)


def test_unique_path_adds_suffix(tmp_path):
    original = tmp_path / "render.mp4"
    original.touch()
    assert unique_path(original).name == "render (1).mp4"


def test_pick_audio_prefers_matching_prefix(tmp_path):
    (tmp_path / "shot_0001.png").write_bytes(b"frame")
    (tmp_path / "shot.wav").write_bytes(b"audio")
    (tmp_path / "other.wav").write_bytes(b"audio")
    assert pick_audio(tmp_path).name == "shot.wav"
