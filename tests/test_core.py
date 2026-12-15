import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from sfm_core import natural_key, pick_sequence

def test_natural_key_orders_numeric_suffixes():
    names = ["shot10.png", "shot2.png", "shot1.png"]
    assert sorted(names, key=lambda x: natural_key(Path(x))) == ["shot1.png", "shot2.png", "shot10.png"]

def test_pick_sequence_ignores_non_frames(tmp_path):
    (tmp_path / "frame10.png").write_bytes(b"")
    (tmp_path / "frame2.png").write_bytes(b"")
    (tmp_path / "notes.txt").write_text("ignore")
    assert [p.name for p in pick_sequence(tmp_path)] == ["frame2.png", "frame10.png"]
