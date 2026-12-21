import pandas as pd
from pathlib import Path
from datetime import datetime, timezone

def save_processed_reviews(df, appid, root=None):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Expected a Pandas DataFrame")

    if df.empty:
        raise ValueError("DataFrame is empty")
    try:
        date = datetime.now(timezone.utc)
        formated = date.strftime("%Y-%m-%d_%H-%M-%S_%f")

        root = Path(__file__).resolve().parents[2] if root is None else Path(root)
        directory = root/"data"/"processed"/str(appid)
        directory.mkdir(parents=True, exist_ok=True)
        file_path = directory/f"reviews_{formated}.parquet"

        df.to_parquet(path=file_path, engine="pyarrow", compression="zstd", index=False)

    except FileNotFoundError as errf:
        print(f"File Not Found Error: {errf}")

    except PermissionError as errp:
        print(f"Permission Error: {errp}")

    except OSError as erro:
        print(f"OS Error: {erro}")

    except TypeError as errt:
        print(F"Type Error: {errt}")

    except ValueError as errv:
        print(f"Value Error: {errv}")

    except ImportError as erri:
        print(f"Import Error: {erri}")


    else:
        print(f"File saved successfully: {file_path}")
        return file_path

    return None