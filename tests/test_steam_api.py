import pytest
import requests
import json
from unittest.mock import patch, Mock, call

from src.extraction.steam_api import fetch_reviews, save_reviews

@pytest.fixture
def expected_data():
    expected_data = {
            "reviews": [
                {
                    "recomendationid": "12345",
                    "review": "Great game",
                    "voted_up": True
                }
            ],
            "cursor": "ABC123"
        }
    return expected_data

@pytest.fixture
def fake_response(expected_data):
    fake_response = Mock()

    fake_response.json.return_value = {
        "response":expected_data
    }
    return fake_response



def test_successful_request(expected_data, fake_response):
    with patch("src.extraction.steam_api.requests.get") as mock_get:
        mock_get.return_value = fake_response
        result = fetch_reviews(553850)
        assert result == expected_data
        assert mock_get.call_count == 1

def test_timeout_recovery(expected_data, fake_response):
    with(
        patch("src.extraction.steam_api.requests.get") as mock_get,
        patch("src.extraction.steam_api.time.sleep") as mock_sleep
    ):
        mock_get.side_effect = [
            requests.exceptions.Timeout("Simulated Timeout"),
            fake_response
        ]
        result = fetch_reviews(553850)
        assert result == expected_data
        assert mock_get.call_count == 2
        mock_sleep.assert_called_once_with(2)

def test_connection_error_recovery(expected_data, fake_response):
    with(
        patch("src.extraction.steam_api.requests.get") as mock_get,
        patch("src.extraction.steam_api.time.sleep") as mock_sleep
    ):
        mock_get.side_effect = [
            requests.exceptions.ConnectionError("Simulated Connection Error"),
            fake_response
        ]
        result = fetch_reviews(553850)
        assert result == expected_data
        assert mock_get.call_count == 2
        mock_sleep.assert_called_once_with(2)

def test_rate_limit_recovery(expected_data, fake_response):
    failed_response = Mock()
    failed_response.status_code = 429

    http_error = requests.exceptions.HTTPError(
        "Simulated HTTP Error",
        response=failed_response
    )

    failed_response.raise_for_status.side_effect = http_error

    with(
        patch("src.extraction.steam_api.requests.get") as mock_get,
        patch("src.extraction.steam_api.time.sleep") as mock_sleep
    ):
        mock_get.side_effect = [
            failed_response,
            fake_response
        ]
        result = fetch_reviews(553850)
        assert result == expected_data
        assert mock_get.call_count == 2
        mock_sleep.assert_called_once_with(2)

def test_forbidden_termination():
    failed_response = Mock()
    failed_response.status_code = 403

    http_error = requests.exceptions.HTTPError(
        "Simulated HTTP Error",
        response=failed_response
    )

    failed_response.raise_for_status.side_effect = http_error

    with(
        patch("src.extraction.steam_api.requests.get") as mock_get,
        patch("src.extraction.steam_api.time.sleep") as mock_sleep
    ):
        mock_get.return_value = failed_response
        result = fetch_reviews(553850)
        assert result is None
        assert mock_get.call_count == 1
        mock_sleep.assert_not_called()

def test_exhausted_retries():

    with(
        patch("src.extraction.steam_api.requests.get") as mock_get,
        patch("src.extraction.steam_api.time.sleep") as mock_sleep
    ):
        mock_get.side_effect =  requests.exceptions.Timeout("Simulated Timeout")
        
        result = fetch_reviews(553850)
        assert result is None
        assert mock_get.call_count == 4
        assert mock_sleep.call_args_list == [call(2), call(4), call(8)]

def test_save_reviews(expected_data, tmp_path):
    appid = 553850
    file_path = save_reviews(expected_data, appid, root=tmp_path)
    assert file_path is not None
    assert file_path.exists()
    assert file_path.suffix ==  ".json"
    assert file_path.parent.name == str(appid)

    with open(file_path, "r", encoding="utf-8") as file:
        saved_data = json.load(file)
    metadata = saved_data["metadata"]

    assert metadata["appid"] == appid
    assert metadata["review_count"] == len(expected_data["reviews"])
    assert metadata["source"] == "Steam"
    assert metadata["language"] == "english"

    assert saved_data["data"] == expected_data
    
def test_file_versioning(expected_data, tmp_path):
    appid = 553850
    file_path_one = save_reviews(expected_data, appid, root=tmp_path)
    file_path_two = save_reviews(expected_data, appid, root=tmp_path)

    assert file_path_one is not None
    assert file_path_one.exists()

    assert file_path_two is not None
    assert file_path_two.exists()

    assert file_path_one != file_path_two

    f1_directory = file_path_one.parent
    f2_directory = file_path_two.parent

    assert f1_directory == f2_directory

    files = list(f1_directory.glob("*.json"))
    assert len(files) == 2

def test_save_permission_error(expected_data, tmp_path):
    appid = 553850
    with patch("builtins.open") as mock_open:
        mock_open.side_effect = PermissionError("Simulated permission error")
        results = save_reviews(expected_data, appid, root=tmp_path)
        assert results is None
        assert mock_open.call_count == 1

        files = list(tmp_path.rglob("*.json"))
        assert len(files) == 0
        
def test_save_os_error(expected_data, tmp_path):  
    appid = 553850
    with patch("builtins.open") as mock_open:
        mock_open.side_effect = OSError("Simulated OS error")
        results = save_reviews(expected_data, appid, root=tmp_path)
        assert results is None
        assert mock_open.call_count == 1

        files = list(tmp_path.rglob("*.json"))
        assert len(files) == 0

def test_save_type_error(expected_data, tmp_path):  
    appid = 553850
    with patch("src.extraction.steam_api.json.dump") as mock_dump:
        mock_dump.side_effect = TypeError("Simulated type error")
        results = save_reviews(expected_data, appid, root=tmp_path)
        assert results is None
        assert mock_dump.call_count == 1
