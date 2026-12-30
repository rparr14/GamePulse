import pytest
import pandas as pd
import duckdb

from datetime import date

from src.database.connection import get_connection
from src.database.schema import initialize_database
from src.database.ingestion import insert_game, insert_reviews
from src.transformation.transformer import transform_reviews
from src.transformation.features import engineer_features
from src.transformation.storage import save_processed_reviews

from src.analytics.queries import (
    get_registered_games,
    get_game_review_counts,
    get_game_overview,
    get_player_experience_breakdown,
    get_daily_review_trends,
    get_rolling_review_trends,
    get_gpu_breakdown,
    get_top_reviews
)

@pytest.fixture
def analytics_db(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset["metadata"]["appid"]

    file_path = save_processed_reviews(df_copy, appid, tmp_path)

    with get_connection(tmp_path) as conn:
        initialize_database(conn)

        insert_game(conn, appid, "Helldivers 2")
        insert_game(conn, 230410, "Warframe")

        insert_reviews(conn, file_path)

        yield conn

def test_registered_games(analytics_db):
    result = get_registered_games(analytics_db)

    assert isinstance(result, pd.DataFrame)
    assert result.shape[0] == 2

    assert result["game_name"].tolist() == ["Helldivers 2", "Warframe"]
    assert result["app_id"].tolist() == [553850, 230410]

def test_game_review_counts(analytics_db):
    result = get_game_review_counts(analytics_db)

    assert isinstance(result, pd.DataFrame)
    assert result.shape[0] == 2
    assert result["game_name"].tolist() == ["Helldivers 2", "Warframe"]
    assert result["app_id"].tolist() == [553850, 230410]
    assert result["total_reviews"].tolist() == [3,0]

def test_game_overview(analytics_db):
    result = get_game_overview(analytics_db, 553850)
    print(result.columns.tolist())

    assert isinstance(result, pd.DataFrame)
    assert result.shape[0] == 1

    row = result.iloc[0]

    assert row["app_id"] == 553850
    assert row["game_name"] == "Helldivers 2"

    assert row["total_reviews"] == 3
    assert row["positive_reviews"] == 1
    assert row["negative_reviews"] == 2

    assert row["positive_review_percentage"] == pytest.approx(33.33)
    assert row["negative_review_percentage"] == pytest.approx(66.67)

    assert row["average_playtime_hours"] == pytest.approx(77.17)
    assert row["median_playtime_hours"] == pytest.approx(30.00)
    assert row["maximum_playtime_hours"] == pytest.approx(200.00)
    assert row["average_playtime_at_review_hours"] == pytest.approx(57.00)

    assert row["total_helpful_votes"] == 23
    assert row["average_review_word_count"] == pytest.approx(3.33)

def test_empty_game_overview(analytics_db):
    result = get_game_overview(analytics_db, 230410)

    assert isinstance(result, pd.DataFrame)
    assert result.shape[0] == 1

    row = result.iloc[0]

    assert row["app_id"] == 230410
    assert row["game_name"] == "Warframe"

    assert row["total_reviews"] == 0
    assert row["positive_reviews"] == 0
    assert row["negative_reviews"] == 0
    assert row["total_helpful_votes"] == 0

    missing_columns = [
        "positive_review_percentage",
        "negative_review_percentage",
        "average_playtime_hours",
        "median_playtime_hours",
        "maximum_playtime_hours",
        "average_playtime_at_review_hours",
        "average_review_word_count"
    ]

    assert row[missing_columns].isna().all()

def test_player_experience_breakdown(analytics_db):
    result = get_player_experience_breakdown(
        analytics_db, 553850
    )

    assert isinstance(result, pd.DataFrame)
    assert result.shape[0] == 3

    assert result["player_experience"].tolist() == [
        "new",
        "experienced",
        "veteran"
    ]

    assert result["total_reviews"].tolist() == [1, 1, 1]
    assert result["positive_reviews"].tolist() == [0, 0, 1]
    assert result["negative_reviews"].tolist() == [1, 1, 0]

    assert result["positive_review_percentage"].tolist() == [
        0.0, 0.0, 100.0
    ]

    assert result["negative_review_percentage"].tolist() == [
        100.0, 100.0, 0.0
    ]

    assert result["average_playtime_at_review_hours"].tolist() == [
        1.0, 20.0, 150.0
    ]

def test_daily_review_trends(analytics_db):
    result = get_daily_review_trends(analytics_db, 553850)

    assert isinstance(result, pd.DataFrame)
    assert result.shape[0] == 3

    assert pd.to_datetime(result["review_date"]).dt.date.tolist() == [
        date(2025, 12, 6),
        date(2025, 12, 8),
        date(2025, 12, 9)
    ]

    assert result["total_reviews"].tolist() == [1, 1, 1]
    assert result["positive_reviews"].tolist() == [1, 0, 0]
    assert result["negative_reviews"].tolist() == [0, 1, 1]

    assert result["positive_review_percentage"].tolist() == [
        100.0, 0.0, 0.0
    ]

    assert result["negative_review_percentage"].tolist() == [
        0.0, 100.0, 100.0
    ]

def test_daily_review_date_filter(analytics_db):
    result = get_daily_review_trends(
        analytics_db,
        553850,
        start_date=date(2025, 12, 8),
        end_date=date(2025, 12, 9)
    )

    assert result.shape[0] == 2

    assert pd.to_datetime(result["review_date"]).dt.date.tolist() == [
        date(2025, 12, 8),
        date(2025, 12, 9)
    ]

    assert result["total_reviews"].tolist() == [1, 1]
    assert result["positive_reviews"].tolist() == [0, 0]
    assert result["negative_reviews"].tolist() == [1, 1]

def test_rolling_review_trends(analytics_db):
    result = get_rolling_review_trends(analytics_db, 553850)

    assert isinstance(result, pd.DataFrame)
    assert result.shape[0] == 3

    assert result["rolling_7_day_total_reviews"].tolist() == [1, 2, 3]
    assert result["rolling_7_day_positive_reviews"].tolist() == [1, 1, 1]
    assert result["rolling_7_day_negative_reviews"].tolist() == [0, 1, 2]

    assert result["rolling_7_day_positive_review_percentage"].tolist() == [
        100.0, 50.0, 33.33
    ]

    assert result["rolling_7_day_negative_review_percentage"].tolist() == [
        0.0, 50.0, 66.67
    ]

    assert pd.isna(result["previous_positive_review_percentage"].iloc[0])
    assert result["previous_positive_review_percentage"].iloc[1:].tolist() == [
        100.0, 0.0
    ]

    assert pd.isna(result["positive_review_percentage_change"].iloc[0])
    assert result["positive_review_percentage_change"].iloc[1:].tolist() == [
        -100.0, 0.0
    ]

def test_rolling_review_date_gap(analytics_db):
    analytics_db.execute("""
        UPDATE reviews
        SET review_date = DATE '2025-12-20'
        WHERE review_id = '103';
    """)

    result = get_rolling_review_trends(analytics_db, 553850)

    assert result.shape[0] == 3

    assert result["rolling_7_day_total_reviews"].tolist() == [1, 2, 1]
    assert result["rolling_7_day_positive_reviews"].tolist() == [1, 1, 0]
    assert result["rolling_7_day_negative_reviews"].tolist() == [0, 1, 1]

    assert result["rolling_7_day_positive_review_percentage"].tolist() == [
        100.0, 50.0, 0.0
    ]

def test_gpu_breakdown(analytics_db):
    analytics_db.execute("""
        UPDATE reviews
        SET gpu_name = 'Test GPU'
        WHERE review_id IN ('101', '102');
    """)

    analytics_db.execute("""
        UPDATE reviews
        SET gpu_name = NULL
        WHERE review_id = '103';
    """)

    result = get_gpu_breakdown(analytics_db, 553850, min_reviews=2)

    assert isinstance(result, pd.DataFrame)
    assert result.shape[0] == 1

    row = result.iloc[0]

    assert row["gpu_name"] == "Test GPU"
    assert row["total_reviews"] == 2
    assert row["positive_reviews"] == 1
    assert row["negative_reviews"] == 1
    assert row["positive_review_percentage"] == 50.0
    assert row["negative_review_percentage"] == 50.0
    assert row["average_playtime_at_review_hours"] == 85.0

def test_gpu_minimum_reviews(analytics_db):
    analytics_db.execute("""
        UPDATE reviews
        SET gpu_name = 'Test GPU'
        WHERE review_id IN ('101', '102');
    """)

    analytics_db.execute("""
        UPDATE reviews
        SET gpu_name = NULL
        WHERE review_id = '103';
    """)

    result = get_gpu_breakdown(analytics_db, 553850, min_reviews=3)

    assert isinstance(result, pd.DataFrame)
    assert result.empty

def test_top_reviews(analytics_db):
    result = get_top_reviews(analytics_db, 553850)

    assert isinstance(result, pd.DataFrame)
    assert result.shape[0] == 2

    assert result["review_id"].tolist() == ["101", "102"]
    assert result["helpful_votes"].tolist() == [15, 8]
    assert result["recommended"].tolist() == [True, False]

def test_top_reviews_limit(analytics_db):
    result = get_top_reviews(analytics_db, 553850, limit=1)

    assert result.shape[0] == 1
    assert result["review_id"].iloc[0] == "101"
    assert result["helpful_votes"].iloc[0] == 15

def test_top_positive_reviews(analytics_db):
    result = get_top_reviews(analytics_db, 553850, recommended=True)

    assert result.shape[0] == 1
    assert result["review_id"].tolist() == ["101"]
    assert result["recommended"].all()

def test_top_negative_reviews(analytics_db):
    result = get_top_reviews(analytics_db, 553850, recommended=False)

    assert result.shape[0] == 1
    assert result["review_id"].tolist() == ["102"]
    assert not result["recommended"].any()

def test_daily_review_view_refresh(analytics_db):
    before = get_daily_review_trends(analytics_db, 553850)

    assert before["positive_reviews"].tolist() == [1, 0, 0]
    assert before["negative_reviews"].tolist() == [0, 1, 1]

    analytics_db.execute("""
        UPDATE reviews
        SET recommended = TRUE
        WHERE review_id = '102';
    """)

    after = get_daily_review_trends(analytics_db, 553850)

    assert after["total_reviews"].tolist() == [1, 1, 1]
    assert after["positive_reviews"].tolist() == [1, 1, 0]
    assert after["negative_reviews"].tolist() == [0, 0, 1]

    assert after["positive_review_percentage"].tolist() == [
        100.0, 100.0, 0.0
    ]

    assert after["negative_review_percentage"].tolist() == [
        0.0, 0.0, 100.0
    ]