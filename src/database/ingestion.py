import duckdb
from pathlib import Path
from src.database.connection import get_connection
from src.database.schema import initialize_database

def insert_game(conn: duckdb.DuckDBPyConnection, appid: int, game_name: str):
    conn.execute("""
        INSERT INTO games (app_id, game_name)
        VALUES (?, ?)
        ON CONFLICT (app_id) DO NOTHING;
    """, [appid, game_name])

def insert_reviews(conn: duckdb.DuckDBPyConnection, file_path):
    if not isinstance(conn, duckdb.DuckDBPyConnection):
        raise TypeError("Connection is not a DuckDBPyConnection")

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File does not exist: {file_path}")

    if not file_path.is_file():
        raise ValueError(f"Path is not a file: {file_path}")

    if file_path.suffix.lower() != ".parquet":
        raise ValueError("File extension is not .parquet")
    
    records_before = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
    incoming_reviews = conn.execute("SELECT COUNT(*) FROM read_parquet(?)", [str(file_path)]).fetchone()[0]

    updated_reviews = conn.execute("""
        SELECT COUNT(*)
        FROM reviews AS r
        INNER JOIN read_parquet(?) AS p
            ON r.review_id = p.review_id
        WHERE p.app_id = r.app_id
            AND p.created_at = r.created_at
            AND p.collected_at IS NOT NULL
            AND (
                r.collected_at IS NULL
                OR p.collected_at > r.collected_at
            );
    """, [str(file_path)]).fetchone()[0]

    conn.execute("""
        INSERT INTO reviews BY NAME
        SELECT *
        FROM read_parquet(?)
        ON CONFLICT (review_id) DO UPDATE
        SET
            review_text = EXCLUDED.review_text,
            recommended = EXCLUDED.recommended,
            updated_at = EXCLUDED.updated_at,
            language = EXCLUDED.language,
            playtime_total_minutes = EXCLUDED.playtime_total_minutes,
            playtime_at_review_minutes = EXCLUDED.playtime_at_review_minutes,
            playtime_last_two_weeks_minutes = EXCLUDED.playtime_last_two_weeks_minutes,
            last_played_at = EXCLUDED.last_played_at,
            author_review_count = EXCLUDED.author_review_count,
            helpful_votes = EXCLUDED.helpful_votes,
            weighted_vote_score = EXCLUDED.weighted_vote_score,
            comment_count = EXCLUDED.comment_count,
            steam_purchase = EXCLUDED.steam_purchase,
            refunded = EXCLUDED.refunded,
            cpu_name = EXCLUDED.cpu_name,
            system_ram_mb = EXCLUDED.system_ram_mb,
            operating_system = EXCLUDED.operating_system,
            gpu_name = EXCLUDED.gpu_name,
            vram_mb = EXCLUDED.vram_mb,
            deck_playtime_at_review_minutes = EXCLUDED.deck_playtime_at_review_minutes,
            primarily_played_on_steam_deck = EXCLUDED.primarily_played_on_steam_deck,
            received_for_free = EXCLUDED.received_for_free,
            written_during_early_access = EXCLUDED.written_during_early_access,
            funny_votes = EXCLUDED.funny_votes,
            cleaned_review_text = EXCLUDED.cleaned_review_text,
            has_review_text = EXCLUDED.has_review_text,
            playtime_total_hours = EXCLUDED.playtime_total_hours,
            playtime_at_review_hours = EXCLUDED.playtime_at_review_hours,
            playtime_last_two_weeks_hours = EXCLUDED.playtime_last_two_weeks_hours,
            playtime_since_review_hours = EXCLUDED.playtime_since_review_hours,
            review_word_count = EXCLUDED.review_word_count,
            review_character_count = EXCLUDED.review_character_count,
            review_edited = EXCLUDED.review_edited,
            player_experience = EXCLUDED.player_experience,
            has_hardware_data = EXCLUDED.has_hardware_data,
            collected_at = EXCLUDED.collected_at
        WHERE EXCLUDED.app_id = reviews.app_id
            AND EXCLUDED.created_at = reviews.created_at
            AND EXCLUDED.collected_at IS NOT NULL
            AND (
                reviews.collected_at IS NULL
                OR EXCLUDED.collected_at > reviews.collected_at
            );
    """, [str(file_path)])

    records_after = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
    inserted_reviews = records_after - records_before
    skipped_reviews = incoming_reviews - inserted_reviews - updated_reviews

    report = {
        "incoming_reviews": incoming_reviews,
        "records_before": records_before,
        "records_after": records_after,
        "inserted_reviews": inserted_reviews,
        "updated_reviews": updated_reviews,
        "skipped_reviews": skipped_reviews
    }

    return report

def backfill_collection_timestamps(conn: duckdb.DuckDBPyConnection, file_path):
    conn.execute("""
        UPDATE reviews AS r
        SET collected_at = p.collected_at
        FROM read_parquet(?) AS p
        WHERE r.review_id = p.review_id
            AND r.app_id = p.app_id
            AND r.collected_at IS NULL;
    """, [str(file_path)])

if __name__ == "__main__":
    with get_connection() as conn:
        initialize_database(conn)

        file_path = "data/processed/553850/reviews_2026-12-28_01-09-49_508996.parquet"

        report = insert_reviews(conn, file_path)

        for key, value in report.items():
            print(f"{key}: {value:,}")


