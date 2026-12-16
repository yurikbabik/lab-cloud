from config.db_config import db_cursor


class FactDAO:
    def get_all(self):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT f.*, m.title 
                FROM Facts f
                LEFT JOIN Movies m ON f.movie_id = m.movie_id
            """)
            data = cursor.fetchall()
        return data

    def get_by_id(self, fact_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT f.*, m.title 
                FROM Facts f
                LEFT JOIN Movies m ON f.movie_id = m.movie_id
                WHERE f.fact_id = %s
            """, (fact_id,))
            data = cursor.fetchone()
        return data

    def create(self, fact):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO Facts (movie_id, fact_text) VALUES (%s, %s)",
                (fact["movie_id"], fact["fact_text"])
            )
            fact_id = cursor.lastrowid
        return fact_id

    def update(self, fact_id, fact):
        with db_cursor() as cursor:
            cursor.execute(
                "UPDATE Facts SET movie_id = %s, fact_text = %s WHERE fact_id = %s",
                (fact["movie_id"], fact["fact_text"], fact_id)
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, fact_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM Facts WHERE fact_id = %s", (fact_id,))
            rows_affected = cursor.rowcount
        return rows_affected

    def get_by_movie(self, movie_id):
        """М:1 - Вивести всі цікаві факти для фільму"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT f.*, m.title, m.release_year
                FROM Facts f
                LEFT JOIN Movies m ON f.movie_id = m.movie_id
                WHERE f.movie_id = %s
            """, (movie_id,))
            data = cursor.fetchall()
        return data
