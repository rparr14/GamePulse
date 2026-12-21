import requests
import json
import time
from pathlib import Path
from datetime import datetime, timezone

def fetch_reviews(appid, num_per_page=10, cursor="*", max_retries=3):

    #API endpoint
    url = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"

    #request params
    params = {
        "appid": appid,
        "filter": 1,
        "languages": ["english"],
        "review_type": 0, 
        "num_per_page": num_per_page,
        "cursor": cursor
    }

    #seralize params into json
    json_params = json.dumps(params)

    request_params = {
        "input_json": json_params
    }


    retry_codes = {429,500,502,503,504}
    attempts = 0

    #http request
    while attempts <= max_retries:
        try:
            if attempts:
                time.sleep(2**attempts)
            
            response = requests.get(url, params=request_params, timeout=30)
            response.raise_for_status()

            #deserialize
            data = response.json()   
        
        except requests.exceptions.Timeout as errt:
            print(f"Timeout Error: {errt}")
            
            
        except requests.exceptions.ConnectionError as errc:
            print(f"Connection Error: {errc}")
            
            
        except requests.exceptions.HTTPError as errh:
            print(f"HTTP Error: {errh}")
            status_code = errh.response.status_code
            if status_code not in retry_codes:
                return None
            
        except requests.exceptions.RequestException as erre:
            print(f"Request Exception: {erre}")
            break

        else:
            #return extracted data
            return data["response"]
        
        attempts +=1

    return None

def save_reviews(data, appid, source="Steam", language="english", root=None):

    try:
        date = datetime.now(timezone.utc)
        formated = date.strftime("%Y-%m-%d_%H-%M-%S_%f")
        date_dictionary = date.isoformat()

        dataset={
            "metadata": {
                "appid": appid,
                "collected_at": date_dictionary,
                "review_count": len(data["reviews"]),
                "source": source,
                "language": language
            },
            "data": data
        }
        
        
        root = Path(__file__).resolve().parents[2] if root is None else Path(root)
        directory = root/"data"/"raw"/str(appid)
        directory.mkdir(parents=True, exist_ok=True)
        file_path = directory/f"reviews_{formated}.json"

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(dataset, file, indent=4)
    except PermissionError as errp:
        print(f"Permison Error: {errp}")

    except OSError as erro:
        print(f"OS Error: {erro}")

    except TypeError as errt:
        print(f"Type Error: {errt}")

    else:
        print(f"File saved successfully: {file_path}")
        return file_path

    return None


    


if __name__ == "__main__":
    games = [
        {"name": "Helldivers 2", "appid": 553850, "count": 10},
        {"name": "Apex Legends", "appid": 1172470, "count": 25},
        {"name": "Warframe", "appid": 230410, "count": 50},
        {"name": "Destiny 2", "appid": 1085660, "count": 100}
    ]

    for game in games:
        result = fetch_reviews(game["appid"], game["count"])

        if result is None:
            received = None
            test_status = "FAILED"

        else:
            received = len(result["reviews"])
            test_status = "PASSED" if received == game["count"] else "FAILED"

        print(
            f"Game: {game["name"]}\n"
            f"Requested: {game["count"]}\n"
            f"Received: {received}\n"
            f"Test: {test_status}\n"
        )

        if result is not None:
            save_reviews(result, game["appid"])
