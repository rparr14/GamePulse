import pandas as pd
import re
from src.transformation.transformer import transform_reviews

def test_successful_transformation(sample_dataset):
    df = transform_reviews(sample_dataset)

    assert isinstance(df, pd.DataFrame)

    rows, cols = df.shape

    assert rows == 3
    assert cols == 30

def test_column_schema(sample_dataset):
    df = transform_reviews(sample_dataset)

    expected_columns = [
        "review_id",
        "app_id",
        "review_text",
        "recommended",
        "created_at",
        "updated_at",
        "language",
        "playtime_total_minutes",
        "playtime_at_review_minutes",
        "playtime_last_two_weeks_minutes",
        "last_played_at",
        "author_review_count",
        "helpful_votes",
        "weighted_vote_score",
        "comment_count",
        "steam_purchase",
        "refunded",
        "cpu_name",
        "system_ram_mb",
        "operating_system",
        "gpu_name",
        "vram_mb",
        "deck_playtime_at_review_minutes",
        "primarily_played_on_steam_deck",
        "received_for_free",
        "written_during_early_access",
        "funny_votes",
        "cleaned_review_text",
        "has_review_text",
        "collected_at"
    ]

    assert df.columns.tolist() == expected_columns

def test_app_id_assignment(sample_dataset):
    df = transform_reviews(sample_dataset)
    appid = sample_dataset["metadata"]["appid"]

    assert (df['app_id'] == appid).all()
    assert not df['app_id'].isna().any()

def test_privacy(sample_dataset):
    df = transform_reviews(sample_dataset)

    assert 'author.steamid' not in df.columns

def test_data_types(sample_dataset):
    df = transform_reviews(sample_dataset)

    expected_types = {
        "review_id": "string",
        "app_id": "Int64",
        "review_text": "string",
        "recommended": "boolean",
        "language": "string",
        "playtime_total_minutes": "Int64",
        "playtime_at_review_minutes": "Int64",
        "playtime_last_two_weeks_minutes": "Int64",
        "author_review_count": "Int64",
        "helpful_votes": "Int64",
        "weighted_vote_score": "Float64",
        "comment_count": "Int64",
        "steam_purchase": "boolean",
        "refunded": "boolean",
        "cpu_name": "string",
        "system_ram_mb": "Int64",
        "operating_system": "string",
        "gpu_name": "string",
        "vram_mb": "Int64",
        "deck_playtime_at_review_minutes": "Int64",
        "primarily_played_on_steam_deck": "boolean",
        "received_for_free": "boolean",
        "written_during_early_access": "boolean",
        "funny_votes": "Int64",
        "cleaned_review_text": "string",
        "has_review_text": "boolean"
    }

    datetime_columns = [
        "created_at",
        "updated_at",
        "last_played_at"
    ]

    for col, expected_type in expected_types.items():
        assert str(df[col].dtype) == expected_type,  f"{col}: unexpected data type"

    for col in datetime_columns:
        assert isinstance(df[col].dtype, pd.DatetimeTZDtype)
        assert str(df[col].dt.tz) == "UTC"

def test_timestamp_conversion(sample_dataset):
    df = transform_reviews(sample_dataset)

    timestamp_created = sample_dataset["data"]["reviews"][0]["timestamp_created"]
    dt_created = pd.Timestamp(timestamp_created, unit="s", tz="UTC")

    timestamp_updated = sample_dataset["data"]["reviews"][0]["timestamp_updated"]
    dt_updated = pd.Timestamp(timestamp_updated, unit="s", tz="UTC")

    timestamp_played = sample_dataset["data"]["reviews"][0]["author"]["last_played"]
    dt_played = pd.Timestamp(timestamp_played, unit="s", tz="UTC")

   
    assert df["created_at"].iloc[0] == dt_created
    assert df["updated_at"].iloc[0] == dt_updated
    assert df["last_played_at"].iloc[0] == dt_played

def test_text_cleaning(sample_dataset):
    df = transform_reviews(sample_dataset)

    origional_review_text = "   Constant   crashes.\nNeeds better optimization.   "
    expected_cleaned_text = "Constant crashes. Needs better optimization."

    assert df["cleaned_review_text"].iloc[1] == expected_cleaned_text
    assert df["review_text"].iloc[1] == origional_review_text

def test_empty_review(sample_dataset):
    df = transform_reviews(sample_dataset)

    assert re.sub(r"\s+","",df["review_text"].iloc[2]) == ''
    assert df["cleaned_review_text"].iloc[2] == ''
    assert df["has_review_text"].tolist() == [True, True, False]

def test_missing_optional_data(sample_dataset):
    df = transform_reviews(sample_dataset)
    hardware_columns = [
        "cpu_name",
        "system_ram_mb",
        "operating_system",
        "gpu_name",
        "vram_mb",
        "deck_playtime_at_review_minutes"
    ]

    assert not df[hardware_columns].iloc[0].isna().any()
    assert df[hardware_columns].iloc[1].isna().any()
    assert df[hardware_columns].iloc[2].isna().any()

