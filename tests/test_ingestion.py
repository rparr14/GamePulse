import pytest
import duckdb
import pandas as pd

from src.database.connection import get_connection
from src.database.schema import initialize_database
from src.database.ingestion import insert_game, insert_reviews, backfill_collection_timestamps
from src.transformation.transformer import transform_reviews
from src.transformation.features import engineer_features
from src.transformation.storage import save_processed_reviews

def test_insert_game(tmp_path):
    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        insert_game(conn, 553850, "Helldivers 2")

        games = conn.execute("SELECT app_id, game_name FROM games").fetchall()

        assert len(games) == 1
        assert games == [(553850, "Helldivers 2")]

def test_duplicate_game_insertion(tmp_path):
    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        insert_game(conn, 553850, "Helldivers 2")
        insert_game(conn, 553850, "Terraria")

        games = conn.execute("SELECT app_id, game_name FROM games").fetchall()
        assert len(games) == 1
        assert games == [(553850, "Helldivers 2")]

def test_successful_review_ingestion(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset["metadata"]["appid"]

    file_path = save_processed_reviews(df_copy, appid, tmp_path)

    with get_connection(tmp_path) as conn:
        initialize_database(conn)
        insert_game(conn, appid, "Helldivers 2")

        report = insert_reviews(conn, file_path)

        assert report.get('incoming_reviews') == 3
        assert report.get('records_before') == 0
        assert report.get('records_after') == 3
        assert report.get('inserted_reviews') == 3
        assert report.get('updated_reviews') == 0
        assert report.get('skipped_reviews') == 0

        num_reviews = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
        assert num_reviews == 3

def test_duplicate_review_ingestion(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset["metadata"]["appid"]

    file_path = save_processed_reviews(df_copy, appid, tmp_path)

    with get_connection(tmp_path) as conn:
        initialize_database(conn)
        insert_game(conn, appid, "Helldivers 2")

        first_report = insert_reviews(conn, file_path)
        assert first_report.get('incoming_reviews') == 3
        assert first_report.get('records_before') == 0
        assert first_report.get('records_after') == 3
        assert first_report.get('inserted_reviews') == 3
        assert first_report.get('updated_reviews') == 0
        assert first_report.get('skipped_reviews') == 0


        second_report = insert_reviews(conn, file_path)
        assert second_report.get('incoming_reviews') == 3
        assert second_report.get('records_before') == 3
        assert second_report.get('records_after') == 3
        assert second_report.get('inserted_reviews') == 0
        assert second_report.get('updated_reviews') == 0
        assert second_report.get('skipped_reviews') == 3

        num_reviews = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
        assert num_reviews == 3

def test_newer_review_update(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset["metadata"]["appid"]

    original_path = save_processed_reviews(df_copy, appid, tmp_path)

    newer_df = df_copy.copy()

    newer_df["collected_at"] += pd.Timedelta(days=1)

    newer_df.loc[
        newer_df["review_id"] == "101", "helpful_votes"
    ] = 100

    newer_path = save_processed_reviews(newer_df, appid, tmp_path)

    with get_connection(tmp_path) as conn:
        initialize_database(conn)
        insert_game(conn, appid, "Helldivers 2")

        first_report = insert_reviews(conn, original_path)
        assert first_report.get('incoming_reviews') == 3
        assert first_report.get('records_before') == 0
        assert first_report.get('records_after') == 3
        assert first_report.get('inserted_reviews') == 3
        assert first_report.get('updated_reviews') == 0
        assert first_report.get('skipped_reviews') == 0


        second_report = insert_reviews(conn, newer_path)
        assert second_report.get('incoming_reviews') == 3
        assert second_report.get('records_before') == 3
        assert second_report.get('records_after') == 3
        assert second_report.get('inserted_reviews') == 0
        assert second_report.get('updated_reviews') == 3
        assert second_report.get('skipped_reviews') == 0

        num_reviews = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
        assert num_reviews == 3

        helpful_vote = conn.execute("""
            SELECT helpful_votes
            FROM reviews
            WHERE review_id = '101'
        """).fetchone()[0]

        assert helpful_vote == 100

        collected_at = conn.execute("""
            SELECT collected_at
            FROM reviews
            WHERE review_id = '101'
        """).fetchone()[0]

        assert collected_at == newer_df["collected_at"].iloc[0]

def test_older_review_update(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset["metadata"]["appid"]

    original_path = save_processed_reviews(df_copy, appid, tmp_path)

    older_df = df_copy.copy()

    older_df["collected_at"] -= pd.Timedelta(days=1)

    older_df.loc[
        older_df["review_id"] == "101", "helpful_votes"
    ] = 100

    older_path = save_processed_reviews(older_df, appid, tmp_path)

    with get_connection(tmp_path) as conn:
        initialize_database(conn)
        insert_game(conn, appid, "Helldivers 2")

        first_report = insert_reviews(conn, original_path)
        assert first_report.get('incoming_reviews') == 3
        assert first_report.get('records_before') == 0
        assert first_report.get('records_after') == 3
        assert first_report.get('inserted_reviews') == 3
        assert first_report.get('updated_reviews') == 0
        assert first_report.get('skipped_reviews') == 0


        second_report = insert_reviews(conn, older_path)
        assert second_report.get('incoming_reviews') == 3
        assert second_report.get('records_before') == 3
        assert second_report.get('records_after') == 3
        assert second_report.get('inserted_reviews') == 0
        assert second_report.get('updated_reviews') == 0
        assert second_report.get('skipped_reviews') == 3

        num_reviews = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
        assert num_reviews == 3

        helpful_vote = conn.execute("""
            SELECT helpful_votes
            FROM reviews
            WHERE review_id = '101'
        """).fetchone()[0]

        assert helpful_vote == 15

        collected_at = conn.execute("""
            SELECT collected_at
            FROM reviews
            WHERE review_id = '101'
        """).fetchone()[0]

        assert collected_at == df_copy["collected_at"].iloc[0]

def test_invalid_connection(tmp_path):
    with pytest.raises(TypeError):
        insert_reviews(None, tmp_path / "reviews.parquet")

def test_missing_file(tmp_path):
    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        with pytest.raises(FileNotFoundError):
            insert_reviews(conn, tmp_path / "nothere.parquet")

def test_invalid_file_path(tmp_path):
    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        with pytest.raises(ValueError):
            insert_reviews(conn, tmp_path)

def test_invalid_file_extension(tmp_path):
    file_path = tmp_path / "reviews.txt"
    file_path.write_text("Invalid file format")

    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        with pytest.raises(ValueError):
            insert_reviews(conn, file_path)

def test_timestamp_backfill(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset["metadata"]["appid"]

    file_path = save_processed_reviews(df_copy, appid, tmp_path)

    with get_connection(tmp_path) as conn:
        initialize_database(conn)
        insert_game(conn, appid, "Helldivers 2")
        insert_reviews(conn, file_path)

        conn.execute("""
            UPDATE reviews
            SET collected_at = NULL;
        """)

        none_populated = conn.execute("SELECT COUNT(collected_at) FROM reviews").fetchone()[0]
        assert none_populated == 0

        backfill_collection_timestamps(conn, file_path)

        populated = conn.execute("SELECT COUNT(collected_at) FROM reviews").fetchone()[0]
        assert populated == 3

        num_reviews = conn.execute(
            "SELECT COUNT(*) FROM reviews"
        ).fetchone()[0]

        assert num_reviews == 3

        timestamps = conn.execute("""
            SELECT collected_at
            FROM reviews
            ORDER BY review_id
        """).fetchall()

        expected_timestamp = df_copy["collected_at"].iloc[0]

        assert timestamps == [(expected_timestamp,)] * 3

        backfill_collection_timestamps(conn, file_path)

        new_timestamps = conn.execute("""
            SELECT collected_at
            FROM reviews
            ORDER BY review_id
        """).fetchall()

        assert new_timestamps == timestamps