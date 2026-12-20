import pandas as pd
import json

def load_dataset(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

    except FileNotFoundError as errf:
        print(f"File not Found Error: {errf}")

    except PermissionError as errf:
        print(f"Permission Error: {errf}")

    except UnicodeDecodeError as erru:
        print(f"Unicode Decode Error: {erru}")

    except json.JSONDecodeError as errj:
        print(f"JSON Decode Error: {errj}")

    except OSError as erro:
        print(f"OS Error: {erro}")

    else:
        return data

    return None

if __name__ == "__main__":
    data_path = "data/raw/553850/reviews_2026-12-19_02-40-08_774144.json"
    data = load_dataset(data_path)

    if data is not None:
        metadata = data["metadata"]
        print(metadata)

        reviews = data["data"]["reviews"]
        df = pd.json_normalize(reviews)

        print(df.columns.tolist())
        print(df.shape)
        print(df.isna().sum())

        for col in df.columns:
            print(col)        
    else:
        print("data failed to load")
