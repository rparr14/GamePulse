import duckdb
from pathlib import Path

def get_connection(root=None) -> duckdb.DuckDBPyConnection:
    root = Path(__file__).resolve().parents[2] if root is None else Path(root)

    directory = root/"data"/"database"
    directory.mkdir(parents=True, exist_ok=True)

    database_path = directory/"gamepulse.duckdb"

    return duckdb.connect(str(database_path))




if __name__ == "__main__":
    with get_connection() as conn:
        result = conn.execute("SELECT 42").fetchone()
        print(result)