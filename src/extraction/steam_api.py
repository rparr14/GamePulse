import requests
import json

def fetch_reviews(appid, num_per_page=10, cursor="*"):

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

    #http request
    try:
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
        
    except requests.exceptions.RequestException as erre:
        print(f"Request Exception: {erre}")

    else:
        #return extracted data
        return data["response"]

    return None

def save_reviews(data, appid):

    file_path= f"data/raw/{appid}.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(f"File saved successfully: {file_path}")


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
