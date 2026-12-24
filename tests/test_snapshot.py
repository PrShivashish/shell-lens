from pathlib import Path
import pandas as pd
import pytest
from shellens.execution import data_store as store


def test_non_destructive_snapshot(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    original = Path("input.csv")
    original.write_text("x\n1\n")
    Path(".shellens").mkdir()
    Path(".shellens/source_path.txt").write_text(str(original))
    store.set_data(pd.DataFrame({"x":[2]}))
    assert pd.read_csv(original).x.tolist() == [1]
    with pytest.raises(FileExistsError):
        store.export_data(original)
    assert store.export_data("result.csv") == 1
    assert pd.read_csv("result.csv").x.tolist() == [2]


def test_failure_preserves_last_good_snapshot(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    store.set_data(pd.DataFrame({"x":[42]}))
    def fail(*args, **kwargs):
        raise OSError("storage full")
    monkeypatch.setattr(pd.DataFrame, "to_parquet", fail)
    with pytest.raises(OSError):
        store.set_data(pd.DataFrame({"x":[0]}))
    assert pd.read_parquet(store.STORAGE_FILE).x.tolist() == [42]
