import pandas as pd

def engineer_features(df):
    required_columns = {
        "playtime_total_minutes",
        "playtime_at_review_minutes",
        "playtime_last_two_weeks_minutes",
        "cleaned_review_text",
        "created_at",
        "updated_at"
    }

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Expected a Pandas DataFrame")

    if df.empty:
        raise ValueError("DataFrame is empty")

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    df_copy = df.copy()

    df_copy["playtime_total_hours"] = df_copy["playtime_total_minutes"] / 60
    df_copy["playtime_at_review_hours"] = df_copy["playtime_at_review_minutes"] / 60
    df_copy["playtime_last_two_weeks_hours"] = df_copy["playtime_last_two_weeks_minutes"] / 60
    df_copy["playtime_since_review_hours"] = df_copy["playtime_total_hours"] - df_copy["playtime_at_review_hours"]

    df_copy["review_word_count"] = df_copy["cleaned_review_text"].str.split().str.len()
    df_copy["review_character_count"] = df_copy["cleaned_review_text"].str.len()
    df_copy["review_edited"] = df_copy["created_at"] < df_copy["updated_at"]

    bins = [0,2,20,100,500,float("inf")]
    lables = ["new", "beginner", "experienced", "verteran", "dedicated"]

    df_copy["player_experience"] = pd.cut(
        df_copy["playtime_at_review_hours"],
        bins=bins,
        labels=lables,
        right=False
    )

    df_copy["review_data"] = df_copy["created_at"].dt.date

    hardware_columns = [
        "cpu_name",
        "gpu_name",
        "system_ram_mb",
        "vram_mb",
        "operating_system"
    ]

    df_copy["has_hardware_data"] = df_copy[hardware_columns].notna().any(axis=1)

    return df_copy