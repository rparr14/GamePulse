import duckdb
from src.database.connection import get_connection
from src.analytics.views import initialize_views

def initialize_database(conn: duckdb.DuckDBPyConnection):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS games(
        app_id BIGINT PRIMARY KEY,
        game_name VARCHAR NOT NULL,
        created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
        );
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews(
        review_id VARCHAR PRIMARY KEY,
        app_id BIGINT NOT NULL REFERENCES games(app_id),
        review_text VARCHAR NOT NULL,
        recommended BOOLEAN NOT NULL,
        created_at TIMESTAMPTZ NOT NULL,
        updated_at TIMESTAMPTZ NOT NULL,
        language VARCHAR NOT NULL,
        playtime_total_minutes BIGINT,
        playtime_at_review_minutes BIGINT,
        playtime_last_two_weeks_minutes BIGINT,
        last_played_at TIMESTAMPTZ,
        author_review_count BIGINT,
        helpful_votes BIGINT,
        weighted_vote_score DOUBLE,
        comment_count BIGINT,
        steam_purchase BOOLEAN,
        refunded BOOLEAN,
        cpu_name VARCHAR,
        system_ram_mb BIGINT,
        operating_system VARCHAR,
        gpu_name VARCHAR,
        vram_mb BIGINT,
        deck_playtime_at_review_minutes BIGINT,
        primarily_played_on_steam_deck BOOLEAN,
        received_for_free BOOLEAN,
        written_during_early_access BOOLEAN,
        funny_votes BIGINT,
        cleaned_review_text VARCHAR,
        has_review_text BOOLEAN,
        playtime_total_hours DOUBLE,
        playtime_at_review_hours DOUBLE,
        playtime_last_two_weeks_hours DOUBLE,
        playtime_since_review_hours DOUBLE,
        review_word_count BIGINT,
        review_character_count BIGINT,
        review_edited BOOLEAN,
        player_experience VARCHAR,
        review_date DATE,
        has_hardware_data BOOLEAN,
        collected_at TIMESTAMPTZ
        );
    """)

    conn.execute("""
        ALTER TABLE reviews
        ADD COLUMN IF NOT EXISTS collected_at TIMESTAMPTZ;
    """)

    initialize_views(conn)

if __name__ == "__main__":
    with get_connection() as conn:
        initialize_database(conn)

        print(conn.execute("""
            SELECT
                COUNT(*) AS total_reviews,
                COUNT(collected_at) AS populated_timestamps
            FROM reviews;
        """).df())
