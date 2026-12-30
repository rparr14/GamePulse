import duckdb

from src.database.connection import get_connection

def initialize_views(
    conn: duckdb.DuckDBPyConnection
):
    conn.execute("""
        CREATE OR REPLACE VIEW daily_review_stats AS
        SELECT
            app_id,
            review_date,
            COUNT(*) AS total_reviews,

            COUNT(review_id) FILTER (WHERE recommended = TRUE)
                AS positive_reviews,

            COUNT(review_id) FILTER (WHERE recommended = FALSE)
                AS negative_reviews,

            ROUND(positive_reviews / NULLIF(total_reviews, 0) * 100, 2)
                AS positive_review_percentage,

            ROUND(negative_reviews / NULLIF(total_reviews, 0) * 100, 2) 
                AS negative_review_percentage,

        FROM reviews
        WHERE review_date IS NOT NULL
        GROUP BY app_id, review_date;
    """)

if __name__ == "__main__":
    with get_connection() as conn:
        initialize_views(conn)

        result = conn.execute("""
            SELECT *
            FROM daily_review_stats
            WHERE app_id = 553850
            ORDER BY review_date ASC;
        """).df()

        print(result.to_string(index=False))