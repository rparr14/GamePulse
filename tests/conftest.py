import pytest

@pytest.fixture
def sample_dataset():
    return {
        "metadata": {
            "appid": 553850,
            "collected_at": "2026-12-19T02:40:08+00:00",
            "review_count": 3,
            "source": "Steam",
            "language": "english"
        },
        "data": {
            "reviews": [
                {
                    "recommendationid": "101",
                    "author": {
                        "steamid": "76561198000000001",
                        "num_reviews": 10,
                        "playtime_forever": 12000,
                        "playtime_at_review": 9000,
                        "playtime_last_two_weeks": 600,
                        "last_played": 1766000000,
                        "deck_playtime_at_review": 120
                    },
                    "language": "english",
                    "review": "Great game! Love the gameplay.",
                    "timestamp_created": 1765000000,
                    "timestamp_updated": 1765100000,
                    "voted_up": True,
                    "votes_up": 15,
                    "votes_funny": 2,
                    "weighted_vote_score": 0.85,
                    "comment_count": 3,
                    "steam_purchase": True,
                    "received_for_free": False,
                    "written_during_early_access": False,
                    "primarily_steam_deck": False,
                    "refunded": False,
                    "hardware": {
                        "os": "Windows 11",
                        "cpu_name": "AMD Ryzen 7 7800X3D",
                        "adapter_description": "NVIDIA RTX 4080",
                        "system_ram": "32768",
                        "vram_size": 16384
                    }
                },
                {
                    "recommendationid": "102",
                    "author": {
                        "steamid": "76561198000000002",
                        "num_reviews": 4,
                        "playtime_forever": 1800,
                        "playtime_at_review": 1200,
                        "playtime_last_two_weeks": 300,
                        "last_played": 1766000000
                    },
                    "language": "english",
                    "review": "   Constant   crashes.\nNeeds better optimization.   ",
                    "timestamp_created": 1765200000,
                    "timestamp_updated": 1765200000,
                    "voted_up": False,
                    "votes_up": 8,
                    "votes_funny": 0,
                    "weighted_vote_score": 0.65,
                    "comment_count": 1,
                    "steam_purchase": True,
                    "received_for_free": False,
                    "written_during_early_access": False,
                    "primarily_steam_deck": False,
                    "refunded": False
                },
                {
                    "recommendationid": "103",
                    "author": {
                        "steamid": "76561198000000003",
                        "num_reviews": 1,
                        "playtime_forever": 90,
                        "playtime_at_review": 60,
                        "playtime_last_two_weeks": 90,
                        "last_played": 1766000000
                    },
                    "language": "english",
                    "review": "",
                    "timestamp_created": 1765300000,
                    "timestamp_updated": 1765300000,
                    "voted_up": False,
                    "votes_up": 0,
                    "votes_funny": 0,
                    "weighted_vote_score": 0.5,
                    "comment_count": 0,
                    "steam_purchase": True,
                    "received_for_free": False,
                    "written_during_early_access": False,
                    "primarily_steam_deck": False,
                    "refunded": False
                }
            ]
        }
    }