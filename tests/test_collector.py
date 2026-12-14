from unittest.mock import patch
import pytest
from src.extraction.collector import collect_reviews

@pytest.fixture
def pages():
    page_one = {
        "reviews": [
            {"recommendationid": "101"},
            {"recommendationid": "102"},
            {"recommendationid": "103"}
        ],
        "cursor": "ABC"
    }

    page_two = {
        "reviews": [
            {"recommendationid": "103"},
            {"recommendationid": "104"},
            {"recommendationid": "105"}
        ],
        "cursor": "DEF"
    }

    return page_one,page_two
 

def test_duplicate_detection(pages, capsys):
    with (
        patch("src.extraction.collector.fetch_reviews") as mock_get,
        patch("src.extraction.collector.time.sleep") as mock_sleep
    ):
        mock_get.side_effect = pages
        result = collect_reviews(553850, 5, 3)
        reviews = result["reviews"]
        collection_stats = result["collection_stats"]
        seen_ids = {review["recommendationid"] for review in reviews}
        collection_stats = result["collection_stats"]
        assert len(reviews) == 5
        assert len(seen_ids) == len(reviews)
        assert collection_stats["duplicate_count"] == 1
        assert collection_stats["page_count"] == 2
        assert collection_stats["target_count"] == 5
        assert collection_stats["collected_count"] == 5
        assert collection_stats["completion_percentage"] == 100.0
        assert collection_stats["completed"]
        assert mock_get.call_count == 2
        assert mock_sleep.call_count == 1