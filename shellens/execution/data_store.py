import pandas as pd
import os
import tempfile
from pathlib import Path

# Persistence path
STORAGE_DIR = ".shellens"
STORAGE_FILE = os.path.join(STORAGE_DIR, "current_data.parquet")

# Default sample data
DEFAULT_DF = pd.DataFrame({
    "age": [22, 25, 30, 35, 40],
    "salary": [20000, 25000, 40000, 50000, 60000],
    "experience": [1, 2, 5, 7, 10]
})

_active_df = None

def get_data():
    global _active_df
    if _active_df is not None:
        return _active_df
    
    # Try loading from disk
    if os.path.exists(STORAGE_FILE):
        try:
            _active_df = pd.read_parquet(STORAGE_FILE)
            return _active_df
        except Exception as exc:
            raise RuntimeError("Cannot read the saved dataset. Load a fresh dataset.") from exc

    _active_df = DEFAULT_DF.copy()
    return _active_df


def set_data(df: pd.DataFrame):
    """Publish a working snapshot without overwriting the source dataset."""
    global _active_df
    folder = Path(STORAGE_FILE).parent
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=folder, suffix=".parquet", delete=False) as tmp:
        stage = Path(tmp.name)
    try:
        df.to_parquet(stage)
        os.replace(stage, STORAGE_FILE)
        _active_df = df.copy()
    finally:
        stage.unlink(missing_ok=True)


def export_data(destination):
    """Export a saved dataset, refusing to overwrite an existing path."""
    dest = Path(destination)
    if dest.suffix.lower() not in (".csv", ".parquet"):
        raise ValueError("Choose a .csv or .parquet destination.")
    if not Path(STORAGE_FILE).is_file():
        raise ValueError("Load a dataset before exporting.")
    frame = pd.read_parquet(STORAGE_FILE)
    with dest.open("xb") as output:
        try:
            if dest.suffix.lower() == ".csv":
                frame.to_csv(output, index=False)
            else:
                frame.to_parquet(output)
        except Exception:
            output.close()
            dest.unlink(missing_ok=True)
            raise
    return len(frame)
