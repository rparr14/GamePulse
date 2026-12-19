from src.extraction.steam_api import fetch_reviews, save_reviews
import time

def collect_reviews(appid, target_count=1000, batch_size=100, delay=1):
    start = time.perf_counter()
    all_reviews = []
    cursor = "*"
    page_count = 0
    seen_ids = set()
    duplicate_count = 0
    progress_percentage = 0

    while len(all_reviews) < target_count:
        remaining = target_count - len(all_reviews)
        request_size = min(remaining, batch_size)
        
        page = fetch_reviews(appid, request_size, cursor)

        if page is None:
            print("Failed Request")
            break

        for review in page["reviews"]:
            review_id = review["recommendationid"]
            if review_id in seen_ids:
                duplicate_count += 1
            else:
                seen_ids.add(review_id)
                all_reviews.append(review)

        if not page["reviews"]:
            break

        page_count += 1

        #calculate eta
        current_time = time.perf_counter()
        elapsed_time = current_time - start

        collection_rate = len(all_reviews)/elapsed_time if elapsed_time else 0

        remaining = target_count - len(all_reviews)
        eta = f"{remaining/collection_rate:.1f}" if collection_rate else "N/A"

        progress_percentage = len(all_reviews)/target_count * 100 if target_count else 100
        print(f"Page {page_count} | Reviews: {len(all_reviews)}/{target_count} | Progress: {progress_percentage:.1f}% | Duplicates: {duplicate_count} | ETA: {eta}s")

        if cursor == page["cursor"]:
            break

        cursor = page["cursor"]

        if len(all_reviews) < target_count:
            time.sleep(delay)

    end = time.perf_counter()
    execution_time = end - start

    collection_rate = len(all_reviews)/execution_time if execution_time else None

    display_rate = f"{collection_rate:.2f}" if collection_rate is not None else "N/A"
    progress_percentage = 100 if not target_count else progress_percentage
    
    print(
        "Collection Summary\n",
        "-" * 30, "\n",
        f"Target Reviews: {target_count}\n",
        f"Collected Reviews: {len(all_reviews)}\n",
        f"Pages Retrieved: {page_count}\n",
        f"Duplicate Count: {duplicate_count}\n",
        f"Execution Time: {execution_time:.2f} seconds\n",
        f"Collection Rate: {display_rate} reviews/sec\n",
        f"Completion: {progress_percentage:.1f}%",
        sep = ""
    )

    completed = len(all_reviews) >= target_count
    result = {
        "reviews": all_reviews,
        "collection_stats":{
            "target_count":target_count,
            "collected_count":len(all_reviews),
            "page_count":page_count,
            "duplicate_count":duplicate_count,
            "execution_time":execution_time,
            "collection_rate":collection_rate,
            "completion_percentage":progress_percentage,
            "completed": completed
        }
    }
    return result

if __name__ == "__main__":
    appid = 553850

    reviews = collect_reviews(appid, target_count=10000)

    if reviews is  None or not reviews["reviews"]:
        print("Failed to collect reviews")
    else:
        file_path = save_reviews(reviews, appid)
        if file_path is not None:
            print("reviews saved successfuly")
        else:
            print("reviews failed to save")
