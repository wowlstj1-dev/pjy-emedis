from pathlib import Path
import pandas as pd

def load_csv(path: Path) -> pd.DataFrame:
    """Load a processed CSV. Missing files return an empty frame, never fabricated data."""
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except (pd.errors.ParserError, UnicodeDecodeError, OSError):
        try:
            return pd.read_csv(path, encoding="cp949")
        except Exception:
            return pd.DataFrame()
