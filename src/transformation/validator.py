import pandas as pd

def validate_reviews(df):
    required_columns = {
        "review_id",
        "app_id",
        "review_text",
        "recommended",
        "created_at",
        "updated_at",
        "language",
        "playtime_total_minutes",
        "playtime_at_review_minutes",
        "helpful_votes",
        "collected_at"
    }

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Expected a Pandas DataFrame")

    if df.empty:
        raise ValueError("DataFrame is empty")

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    essential_columns = [
    "review_id",
    "app_id",
    "review_text",
    "recommended",
    "created_at",
    "updated_at",
    "language",
    "collected_at"
]

    missing_values = df[essential_columns].isna().sum().to_dict()
    duplicate = df["review_id"].duplicated().sum()
    empty = (df["review_text"].str.strip() == "").sum()
    negative_playtime = (df["playtime_total_minutes"] < 0).sum()
    negative_playtime_review = (df["playtime_at_review_minutes"] < 0).sum()
    negative_helpful_votes = (df["helpful_votes"] < 0).sum()
    updated_earlier = (df["updated_at"] < df["created_at"]).sum()

    quality_report = {
        "missing_values": missing_values,
        "duplicate": duplicate,
        "empty": empty,
        "negative_playtime": negative_playtime,
        "negative_playtime_review": negative_playtime_review,
        "negative_helpful_votes": negative_helpful_votes,
        "Invalid_timestamp_order":updated_earlier
    }

    return quality_report