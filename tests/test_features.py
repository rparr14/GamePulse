import pytest
import pandas as pd
from datetime import date
from src.transformation.transformer import transform_reviews
from src.transformation.features import engineer_features

def test_successful_feature_engineering(sample_dataset):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)

    assert isinstance(df_copy, pd.DataFrame)

    rows, cols = df_copy.shape

    assert rows == 3
    assert cols == 39

    assert df.shape[1] == 29

def test_invlaid_input_type():
    invalid_input = []
    with pytest.raises(TypeError, match="Expected a Pandas DataFrame" ):
        engineer_features(invalid_input)

def test_empty_dataframe():
    df = pd.DataFrame()
    with pytest.raises(ValueError, match="DataFrame is empty" ):
        engineer_features(df)

def test_missing_required_columns(sample_dataset):
    df = transform_reviews(sample_dataset)
    df = df.drop(columns=['playtime_total_minutes', 'created_at'])
    with pytest.raises(ValueError, match="Missing required columns:"):
        engineer_features(df)

def test_playtime_calculations(sample_dataset):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)

    assert df_copy["playtime_total_hours"].tolist() == [200, 30, 1.5]
    assert df_copy["playtime_at_review_hours"].tolist() == [150, 20, 1]
    assert df_copy["playtime_last_two_weeks_hours"].tolist() == [10, 5, 1.5]
    assert df_copy["playtime_since_review_hours"].tolist() == [50, 10, 0.5]

def test_review_text_counts(sample_dataset):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)

    assert df_copy["review_word_count"].tolist() == [5, 5, 0]
    assert df_copy["review_character_count"].tolist() == [30, 44, 0]

def test_review_edited(sample_dataset):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)

    assert df_copy["review_edited"].tolist() == [True, False, False]

def test_player_experience(sample_dataset):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)

    assert df_copy["player_experience"].tolist() == ['veteran', 'experienced', 'new']

def test_review_date_extraction(sample_dataset):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)

    expected_dates = [
        date(2025, 12, 6),
        date(2025, 12, 8),
        date(2025, 12, 9)
    ]

    assert df_copy["review_date"].tolist() == expected_dates

def test_hardware_avaliability(sample_dataset):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)

    assert df_copy["has_hardware_data"].tolist() == [True, False, False]

    df.loc[1, 'cpu_name'] = 'Intel Core i7'
    df_copy = engineer_features(df)

    assert df_copy["has_hardware_data"].tolist() == [True, True, False]