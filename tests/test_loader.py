import pytest
import json
from unittest.mock import patch
from src.transformation.loader import load_dataset

@pytest.fixture
def sample_dataset():
    sample_dataset = {
        "metadata": {
            "appid": 553850,
            "review_count": 2,
            "source": "Steam",
            "language": "english"
        },
        "data": {
            "reviews": [
                {
                    "recommendationid": "12345",
                    "review": "Great game!",
                    "voted_up": True
                },
                {
                    "recommendationid": "67890",
                    "review": "Needs better optimization.",
                    "voted_up": False
                }
            ]
        }
    }

    return sample_dataset

def test_successful_load(sample_dataset, tmp_path):
    file_path = tmp_path/ "reviews.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(sample_dataset, file, indent=4)

    dataset = load_dataset(file_path)

    assert dataset == sample_dataset

def test_file_not_found(tmp_path):
    file_path = tmp_path/ "reviews.json"
    dataset = load_dataset(file_path)
    assert dataset is None

def test_invalid_json(tmp_path):
    file_path = tmp_path/ "reviews.json"

    with open(file_path, "w", encoding="utf-8") as file:
        file.write('{"appid": 553850')

    dataset = load_dataset(file_path)
    assert dataset is None

def test_permission_error(tmp_path):
    file_path = tmp_path/ "reviews.json"
    with patch ("builtins.open") as mock_open:
        mock_open.side_effect = PermissionError("Simulated Permission Error")
        dataset = load_dataset(file_path)

        assert dataset is None 
        mock_open.assert_called_once()

def test_unicode_decode_error(tmp_path):
    file_path = tmp_path/ "reviews.json"

    file_path.write_bytes(b"\xff\xfe\xff")

    dataset = load_dataset(file_path)
    assert dataset is None

def test_os_error(tmp_path):
    file_path = tmp_path/ "reviews.json"
    with patch ("builtins.open") as mock_open:
        mock_open.side_effect = OSError("Simulated OS Error")
        dataset = load_dataset(file_path)

        assert dataset is None 
        mock_open.assert_called_once()
    