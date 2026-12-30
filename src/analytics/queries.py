import duckdb
import pandas as pd
from datetime import date

from src.database.connection import get_connection

def get_registered_games(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    data = conn.execute("""
        SELECT app_id,
            game_name,
            created_at
        FROM games
        ORDER BY game_name ASC;
    """).df()

    return data

def get_game_review_counts(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    data = conn.execute("""
        SELECT
            g.app_id,
            g.game_name, 
            COUNT(r.review_id) AS total_reviews
        FROM games AS g
        LEFT JOIN reviews AS r
            ON g.app_id = r.app_id
        GROUP BY g.app_id, g.game_name
        ORDER BY total_reviews DESC, g.game_name ASC;
    """).df()

    return data

def get_game_overview(conn: duckdb.DuckDBPyConnection, appid: int) -> pd.DataFrame:
    data = conn.execute("""
        SELECT
            g.app_id,
            g.game_name,

            COUNT(r.review_id)
                AS total_reviews,

            COUNT(r.review_id) FILTER (WHERE r.recommended = TRUE)
                AS positive_reviews,

            COUNT(r.review_id) FILTER (WHERE r.recommended = FALSE)
                AS negative_reviews,

            ROUND(positive_reviews / NULLIF(total_reviews, 0) * 100, 2)
                AS positive_review_percentage,

            ROUND(negative_reviews / NULLIF(total_reviews, 0) * 100, 2) 
                AS negative_review_percentage,

            ROUND(AVG(r.playtime_total_hours), 2)
                AS average_playtime_hours,

            ROUND(MEDIAN(r.playtime_total_hours), 2) 
                AS median_playtime_hours,

            ROUND(MAX(r.playtime_total_hours), 2)
                AS maximum_playtime_hours,

            ROUND(AVG(r.playtime_at_review_hours), 2)
                AS average_playtime_at_review_hours,

            COALESCE(SUM(r.helpful_votes), 0)
                AS total_helpful_votes,

            ROUND(AVG(r.review_word_count), 2)
                AS average_review_word_count
        FROM games AS g
        LEFT JOIN reviews AS r
            ON g.app_id = r.app_id
        WHERE g.app_id = ?
        GROUP BY g.app_id, g.game_name;
    """, [appid]).df()

    return data

def get_player_experience_breakdown(conn: duckdb.DuckDBPyConnection, appid: int) -> pd.DataFrame:
    data = conn.execute("""
        SELECT
            player_experience,
            COUNT(*) AS total_reviews,

            COUNT(review_id) FILTER (WHERE recommended = TRUE)
                AS positive_reviews,

            COUNT(review_id) FILTER (WHERE recommended = FALSE)
                AS negative_reviews,

            ROUND(positive_reviews / NULLIF(total_reviews, 0) * 100, 2)
                AS positive_review_percentage,

            ROUND(negative_reviews / NULLIF(total_reviews, 0) * 100, 2) 
                AS negative_review_percentage,

            ROUND(AVG(playtime_at_review_hours), 2)
                AS average_playtime_at_review_hours,

        FROM reviews
        WHERE app_id = ?
        GROUP BY player_experience
        ORDER BY
            CASE
                WHEN player_experience = 'new' THEN 1
                WHEN player_experience = 'beginner' THEN 2
                WHEN player_experience = 'experienced' THEN 3
                WHEN player_experience = 'veteran' THEN 4
                WHEN player_experience = 'dedicated' THEN 5
                ELSE 6
            END ASC;
    """, [appid]).df()

    return data

def get_daily_review_trends(conn: duckdb.DuckDBPyConnection, appid: int, start_date: date | None = None, end_date: date | None = None) -> pd.DataFrame:

    data = conn.execute("""
        SELECT
            review_date,
            total_reviews,
            positive_reviews,
            negative_reviews,
            positive_review_percentage,
            negative_review_percentage
        FROM daily_review_stats
        WHERE app_id = ?
            AND (? IS NULL OR review_date >= ?)
            AND (? IS NULL OR review_date <= ?)
        ORDER BY review_date ASC;
    """, [appid, start_date, start_date, end_date, end_date]).df()

    return data

def get_rolling_review_trends(conn: duckdb.DuckDBPyConnection, appid: int) -> pd.DataFrame:
    data = conn.execute("""
        WITH daily_stats AS (
            SELECT
                review_date,
                total_reviews,
                positive_reviews,
                negative_reviews,
                positive_review_percentage,
                negative_review_percentage
            FROM daily_review_stats
            WHERE app_id = ?
        )
        SELECT
            *,
            SUM(total_reviews) OVER seven_day_window
                AS rolling_7_day_total_reviews,
            
            SUM(positive_reviews) OVER seven_day_window
                AS rolling_7_day_positive_reviews,

            SUM(negative_reviews) OVER seven_day_window
                AS rolling_7_day_negative_reviews,

            ROUND(rolling_7_day_positive_reviews / NULLIF(rolling_7_day_total_reviews, 0) * 100, 2) 
                AS rolling_7_day_positive_review_percentage,

            ROUND(rolling_7_day_negative_reviews / NULLIF(rolling_7_day_total_reviews, 0) * 100, 2) 
                AS rolling_7_day_negative_review_percentage,

            LAG(positive_review_percentage, 1) OVER (ORDER BY review_date) 
                AS previous_positive_review_percentage,

            ROUND(positive_review_percentage - previous_positive_review_percentage, 2)
                AS positive_review_percentage_change

        FROM daily_stats

        WINDOW seven_day_window AS (
            ORDER BY review_date
            RANGE BETWEEN INTERVAL '6 days' PRECEDING
            AND CURRENT ROW
        )
        ORDER BY review_date ASC;
    """, [appid]).df()

    return data

def get_gpu_breakdown(conn: duckdb.DuckDBPyConnection, appid: int, min_reviews: int = 10) -> pd.DataFrame:
    data = conn.execute("""
        SELECT
            gpu_name,
            COUNT(*) AS total_reviews,

            COUNT(review_id) FILTER (WHERE recommended = TRUE)
                AS positive_reviews,

            COUNT(review_id) FILTER (WHERE recommended = FALSE)
                AS negative_reviews,

            ROUND(positive_reviews / NULLIF(total_reviews, 0) * 100, 2)
                AS positive_review_percentage,

            ROUND(negative_reviews / NULLIF(total_reviews, 0) * 100, 2) 
                AS negative_review_percentage,

            ROUND(AVG(playtime_at_review_hours), 2)
                AS average_playtime_at_review_hours        
    
        FROM reviews
        WHERE app_id = ?
            AND gpu_name IS NOT NULL
            AND TRIM(gpu_name) != ''
        GROUP BY gpu_name
        HAVING COUNT(*) >= ?
        ORDER BY negative_review_percentage DESC,
                total_reviews DESC,
                gpu_name ASC;
    """, [appid, min_reviews]).df()

    return data

def get_top_reviews(conn: duckdb.DuckDBPyConnection, appid: int, limit: int = 10, recommended: bool | None = None) -> pd.DataFrame:
    data = conn.execute("""
        SELECT
            review_id,
            review_date,
            cleaned_review_text,
            recommended,
            helpful_votes,
            weighted_vote_score,
            comment_count,
            player_experience,
            playtime_at_review_hours     
    
        FROM reviews
        WHERE app_id == ?
            AND has_review_text = TRUE
            AND(? is NULL OR recommended = ?)
        ORDER BY helpful_votes DESC,
                weighted_vote_score DESC,
                review_id DESC
        LIMIT ?;
    """, [appid, recommended, recommended, limit]).df()

    return data

if __name__ == "__main__":
    with get_connection() as conn:
        result = get_rolling_review_trends(conn, 553850)
        print(result.to_string(index=False))