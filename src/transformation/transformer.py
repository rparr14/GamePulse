import pandas as pd
from src.transformation.loader import load_dataset
from src.transformation.validator import validate_reviews
from src.transformation.features import engineer_features

def transform_reviews(dataset):
    metadata = dataset["metadata"]
    reviews = dataset["data"]["reviews"]

    df = pd.json_normalize(reviews)

    df["appid"] = metadata["appid"]

    essential = [
        "recommendationid",
        "appid",
        "review",
        "voted_up",
        "timestamp_created",
        "timestamp_updated",
        "language"
    ]

    important = [
        "author.playtime_forever",
        "author.playtime_at_review",
        "author.playtime_last_two_weeks",
        "author.last_played",
        "author.num_reviews",
        "votes_up",
        "weighted_vote_score",
        "comment_count",
        "steam_purchase",
        "refunded"
    ]

    optional = [
        "hardware.cpu_name",
        "hardware.system_ram",
        "hardware.os",
        "hardware.adapter_description",
        "hardware.vram_size",
        "author.deck_playtime_at_review",
        "primarily_steam_deck",
        "received_for_free",
        "written_during_early_access",
        "votes_funny"
    ]

    ordered_columns = essential + important + optional

    df = df.reindex(columns=ordered_columns)

    rename_mapping = {
        # Essential columns
        "recommendationid": "review_id",
        "appid": "app_id",
        "review": "review_text",
        "voted_up": "recommended",
        "timestamp_created": "created_at",
        "timestamp_updated": "updated_at",

        # Important columns
        "author.playtime_forever": "playtime_total_minutes",
        "author.playtime_at_review": "playtime_at_review_minutes",
        "author.playtime_last_two_weeks": "playtime_last_two_weeks_minutes",
        "author.last_played": "last_played_at",
        "author.num_reviews": "author_review_count",
        "votes_up": "helpful_votes",

        # Optional columns
        "hardware.cpu_name": "cpu_name",
        "hardware.adapter_description": "gpu_name",
        "hardware.system_ram": "system_ram_mb",
        "hardware.os": "operating_system",
        "hardware.vram_size": "vram_mb",
        "author.deck_playtime_at_review": "deck_playtime_at_review_minutes",
        "primarily_steam_deck": "primarily_played_on_steam_deck",
        "votes_funny": "funny_votes"
    }

    df = df.rename(columns=rename_mapping)

    datetime_change=[
        "created_at",
        "updated_at",
        "last_played_at"
    ]

    for col in datetime_change:
        df[col] = pd.to_datetime(df[col],unit="s", utc=True, errors="coerce")

    integer_change =[
        "system_ram_mb",
        "vram_mb",
        "deck_playtime_at_review_minutes"
    ]

    for col in integer_change:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

    type_mapping = {
        # String columns
        "review_id": "string",
        "review_text": "string",
        "language": "string",
        "cpu_name": "string",
        "gpu_name": "string",
        "operating_system": "string",

        # Integer columns
        "app_id": "Int64",
        "playtime_total_minutes": "Int64",
        "playtime_at_review_minutes": "Int64",
        "playtime_last_two_weeks_minutes": "Int64",
        "author_review_count": "Int64",
        "helpful_votes": "Int64",
        "comment_count": "Int64",
        "funny_votes": "Int64",

        # Floating-point columns
        "weighted_vote_score": "Float64",

        # Boolean columns
        "recommended": "boolean",
        "steam_purchase": "boolean",
        "refunded": "boolean",
        "primarily_played_on_steam_deck": "boolean",
        "received_for_free": "boolean",
        "written_during_early_access": "boolean"
    }

    df = df.astype(type_mapping)

    df['cleaned_review_text'] = (
        df["review_text"]
        .fillna('')
        .str.replace(r'\s+', ' ', regex=True)
        .str.strip()
    )

    df['has_review_text'] = df['cleaned_review_text'] != ''

    return df

if __name__ == "__main__":
    data_path = "data/raw/553850/reviews_2026-12-19_02-40-08_774144.json"
    dataset = load_dataset(data_path)

    if dataset is not None:
        df = transform_reviews(dataset)
        quality_report = validate_reviews(df)
        df = engineer_features(df)
        
        print(df.shape)
        print(df["player_experience"].value_counts())
        print(df["player_experience"].isna().sum())

        '''
        print(
            "Data Quality Report\n",
            "-" * 25, "\n",
            f"Duplicate review IDs: {quality_report["duplicate"]}\n",
            f"Empty Reviews: {quality_report["empty"]}\n",
            f"Negative total playtime: {quality_report["negative_playtime"]}\n",
            f"Negaive playtime at review: {quality_report['negative_playtime_review']}\n",
            f"Negative helpful votes: {quality_report['negative_helpful_votes']}\n",
            f"Invalid timestamp order: {quality_report['Invalid_timestamp_order']}\n"
        )

        print(df.dtypes)
        print(df[["created_at", "updated_at", "last_played_at"]].head())
        print(df.isna().sum())

        print(df["has_review_text"].value_counts())
        '''

        
    else:
        print("Error: Failed to load data")

    