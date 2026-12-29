import pytest
import pandas as pd
from src.transformation.transformer import transform_reviews
from src.transformation.validator import validate_reviews

def test_sucessful_validation(sample_dataset):
    df = transform_reviews(sample_dataset)
    quality_report = validate_reviews(df)

    assert isinstance(quality_report, dict)

    expected_report = {
        "missing_values": {
            "review_id": 0,
            "app_id": 0,
            "review_text": 0,
            "recommended": 0,
            "created_at": 0,
            "updated_at": 0,
            "language": 0,
            "collected_at": 0
        },
        "duplicate": 0,
        "empty": 1,
        "negative_playtime": 0,
        "negative_playtime_review": 0,
        "negative_helpful_votes": 0,
        "Invalid_timestamp_order": 0
    }

    assert quality_report == expected_report

def test_invalid_input_type():
    with pytest.raises(TypeError, match="Expected a Pandas DataFrame"):
        validate_reviews(None)

def test_empty_dataframe():
    df = pd.DataFrame()

    with pytest.raises(ValueError, match="DataFrame is empty"):
        validate_reviews(df)

def test_missing_required_columns(sample_dataset):
    df = transform_reviews(sample_dataset)
    df = df.drop(columns = ["review_id"])

    with pytest.raises(ValueError, match="Missing required columns:"):
        validate_reviews(df)

def test_missing_essential_values(sample_dataset):
    df = transform_reviews(sample_dataset)

    expected_missing = {
        "review_id": 0,
        "app_id": 0,
        "review_text": 1,
        "recommended": 0,
        "created_at": 0,
        "updated_at": 0,
        "language": 1,
        "collected_at": 0
    }

    df.loc[0, "review_text"] = pd.NA
    df.loc[1, "language"] = pd.NA

    quality_report = validate_reviews(df)

    assert quality_report["missing_values"] == expected_missing

def test_duplicate_review_ids(sample_dataset):
    df = transform_reviews(sample_dataset)
    df.loc[1, "review_id"] = df["review_id"].iloc[0]
    quality_report = validate_reviews(df)

    assert quality_report["duplicate"] == 1

def test_negative_playtime(sample_dataset):
    df = transform_reviews(sample_dataset)
    df.loc[0, "playtime_total_minutes"] = -100
    df.loc[1, "playtime_at_review_minutes"] = -50

    quality_report = validate_reviews(df)

    assert quality_report["negative_playtime"] == 1
    assert quality_report["negative_playtime_review"] == 1 

def test_negative_helpful_votes(sample_dataset):
    df = transform_reviews(sample_dataset)
    df.loc[1, "helpful_votes"] = -5

    quality_report = validate_reviews(df)

    assert quality_report["negative_helpful_votes"] == 1

def test_invalid_timestamp_order(sample_dataset):
    df = transform_reviews(sample_dataset)
    timestamp = df["created_at"].iloc[0] - pd.Timedelta(days=1)
    df.loc[0, "updated_at"] = timestamp

    quality_report = validate_reviews(df)


    assert quality_report["Invalid_timestamp_order"] == 1

