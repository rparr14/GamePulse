import pytest
import pandas as pd
from pathlib import Path
from unittest.mock import patch

from src.transformation.transformer import transform_reviews
from src.transformation.features import engineer_features
from src.transformation.storage import save_processed_reviews

def test_successful_storage(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset['metadata']['appid']

    file_path = save_processed_reviews(df_copy, appid, tmp_path)

    assert isinstance(file_path, Path)
    assert file_path.is_file()
    assert file_path.suffix == '.parquet'
    assert file_path.parent == tmp_path / "data" / "processed" / str(appid)

def test_parquet_round_trip(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset['metadata']['appid']

    file_path = save_processed_reviews(df_copy, appid, tmp_path)

    parq_df = pd.read_parquet(file_path)

    pd.testing.assert_frame_equal(parq_df, df_copy)

def test_versioned_filenames(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset['metadata']['appid']

    file_path_1 = save_processed_reviews(df_copy, appid, tmp_path)   
    file_path_2 = save_processed_reviews(df_copy, appid, tmp_path) 

    assert file_path_1  != file_path_2
    assert isinstance(file_path_1, Path)
    assert isinstance(file_path_2, Path)
    assert file_path_1.is_file()
    assert file_path_2.is_file()
    assert file_path_1.parent == file_path_2.parent

def test_invalid_input_type(tmp_path):
    df = []
    appid = 123456
    with pytest.raises(TypeError, match="Expected a Pandas DataFrame" ):
        save_processed_reviews(df, appid, tmp_path)

def test_empty_dataframe(tmp_path):
    df = pd.DataFrame()
    appid = 123456
    with pytest.raises(ValueError, match="DataFrame is empty" ):
        save_processed_reviews(df, appid, tmp_path)

def test_permission_error(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset['metadata']['appid']

    with patch.object(pd.DataFrame, "to_parquet") as mock_to_parquet:
        mock_to_parquet.side_effect = PermissionError("simulated permission error")
        file_path = save_processed_reviews(df_copy, appid, tmp_path)
        assert file_path is None
        mock_to_parquet.assert_called_once()

def test_OS_error(sample_dataset, tmp_path):
    df = transform_reviews(sample_dataset)
    df_copy = engineer_features(df)
    appid = sample_dataset['metadata']['appid']

    with patch.object(pd.DataFrame, "to_parquet") as mock_to_parquet:
        mock_to_parquet.side_effect = OSError("simulated OS error")
        file_path = save_processed_reviews(df_copy, appid, tmp_path)
        assert file_path is None
        mock_to_parquet.assert_called_once()