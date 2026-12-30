import pytest
import duckdb

from src.database.connection import get_connection
from src.database.schema import initialize_database

def test_table_creation(tmp_path):
    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        tables = conn.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'main'
                AND table_type = 'BASE TABLE'
        """).fetchall()

        assert ("games",) in tables
        assert ("reviews",) in tables
        assert len(tables) == 2

def test_schema_idempotency(tmp_path):
    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        conn.execute("""
            INSERT INTO games (app_id, game_name)
            VALUES (553850, 'Helldivers 2');
        """)

        initialize_database(conn)

        tables = conn.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'main'
                AND table_type = 'BASE TABLE'
        """).fetchall()
        assert len(tables) == 2

        games = conn.execute("SELECT COUNT(*) FROM games").fetchone()[0]
        assert games == 1

        game_name = conn.execute("SELECT game_name FROM games WHERE app_id = 553850").fetchone()[0]
        assert game_name == "Helldivers 2"

def test_schema_columns(tmp_path):
    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        columns = conn.execute("DESCRIBE reviews").fetchall()
        assert len(columns) == 40

        columns_names = {row[0] for row in columns}
        assert 'review_id' in columns_names
        assert 'app_id' in columns_names
        assert 'review_text' in columns_names
        assert 'recommended' in columns_names
        assert 'player_experience' in columns_names
        assert 'collected_at' in columns_names

        schema = {row[0]: row[1] for row in columns}

        assert schema.get('collected_at') == "TIMESTAMP WITH TIME ZONE"

def test_primary_key_constraint(tmp_path):
    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        conn.execute("""
            INSERT INTO games (app_id, game_name)
            VALUES (553850, 'Helldivers 2');
        """)

        with pytest.raises(duckdb.ConstraintException):
            conn.execute("""
                INSERT INTO games (app_id, game_name)
                VALUES (553850, 'Terraria');
            """)

        games = conn.execute("SELECT COUNT(*) FROM games").fetchone()[0]
        assert games == 1

        game_name = conn.execute("SELECT game_name FROM games").fetchone()[0]
        assert game_name == "Helldivers 2"

def test_foreign_key_constraint(tmp_path):
    with get_connection(tmp_path) as conn:
        initialize_database(conn)


        with pytest.raises(duckdb.ConstraintException):
            conn.execute("""
                INSERT INTO reviews (
                    review_id,
                    app_id,
                    review_text,
                    recommended,
                    created_at,
                    updated_at,
                    language
                )
                VALUES (
                    '101',
                    553850,
                    'Great game',
                    TRUE,
                    CURRENT_TIMESTAMP,
                    CURRENT_TIMESTAMP,
                    'english'
                );
            """)

        num_reviews = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
        assert num_reviews  == 0

def test_schema_migration(tmp_path):
    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        conn.execute("""
            ALTER TABLE reviews
            DROP COLUMN collected_at;
        """)

        columns = conn.execute("DESCRIBE reviews").fetchall()
        columns_names = {row[0] for row in columns}
        assert 'collected_at' not in columns_names

        initialize_database(conn)
        columns = conn.execute("DESCRIBE reviews").fetchall()
        assert len(columns) == 40
        columns_names = {row[0] for row in columns}
        assert 'collected_at' in columns_names

        schema = {row[0]: row[1] for row in columns}
        
        assert schema.get('collected_at') == "TIMESTAMP WITH TIME ZONE"