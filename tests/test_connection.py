import duckdb
from src.database.connection import get_connection

def test_successful_connection(tmp_path):
    with get_connection(tmp_path) as conn:
        assert isinstance(conn, duckdb.DuckDBPyConnection)

        file_path = tmp_path / "data" / "database" / "gamepulse.duckdb"
        assert file_path.exists()
        assert file_path.is_file()

        test = conn.execute("SELECT 42").fetchone()[0]
        assert test == 42

def test_database_persistence(tmp_path):
    with get_connection(tmp_path) as conn:
        conn.execute("""
            CREATE TABLE test_table (
                id INTEGER PRIMARY KEY
            );
        """)

        conn.execute("""
            INSERT INTO test_table
            VALUES (42);
        """)

    with get_connection(tmp_path) as conn:
        test = conn.execute("""
            SELECT id FROM test_table
        """).fetchone()[0]

        assert test == 42