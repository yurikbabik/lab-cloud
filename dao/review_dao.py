from config.db_config import db_cursor


class ReviewDAO:
    def get_all(self, limit):
        """Останні відгуки, найновіші перші. Без LIMIT відповідь росла б разом із таблицею"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT r.*, m.title, u.username 
                FROM Reviews r
                LEFT JOIN Movies m ON r.movie_id = m.movie_id
                LEFT JOIN Users u ON r.user_id = u.user_id
                ORDER BY r.review_id DESC
                LIMIT %s
            """, (limit,))
            data = cursor.fetchall()
        return data

    def get_by_id(self, review_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT r.*, m.title, u.username 
                FROM Reviews r
                LEFT JOIN Movies m ON r.movie_id = m.movie_id
                LEFT JOIN Users u ON r.user_id = u.user_id
                WHERE r.review_id = %s
            """, (review_id,))
            data = cursor.fetchone()
        return data

    def create(self, review):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO Reviews (movie_id, user_id, review_text) VALUES (%s, %s, %s)",
                (review["movie_id"], review["user_id"], review["review_text"])
            )
            review_id = cursor.lastrowid
        return review_id

    def update(self, review_id, review):
        with db_cursor() as cursor:
            cursor.execute(
                "UPDATE Reviews SET movie_id = %s, user_id = %s, review_text = %s WHERE review_id = %s",
                (review["movie_id"], review["user_id"], review["review_text"], review_id)
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, review_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM Reviews WHERE review_id = %s", (review_id,))
            rows_affected = cursor.rowcount
        return rows_affected

    def get_by_movie(self, movie_id):
        """М:1 - Вивести фільм з вложеним масивом відгуків"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT m.movie_id, m.title, m.release_year,
                       r.review_id, r.review_text, r.review_date, 
                       u.user_id, u.username
                FROM Movies m
                LEFT JOIN Reviews r ON m.movie_id = r.movie_id
                LEFT JOIN Users u ON r.user_id = u.user_id
                WHERE m.movie_id = %s
                ORDER BY r.review_date DESC
            """, (movie_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        movie_data = {
            "movie_id": rows[0]["movie_id"],
            "title": rows[0]["title"],
            "release_year": rows[0]["release_year"],
            "reviews": []
        }

        # Додаємо всі відгуки у вложений масив
        for row in rows:
            if row["review_id"]:  # Перевіряємо, чи є відгук
                review = {
                    "review_id": row["review_id"],
                    "review_text": row["review_text"],
                    "review_date": row["review_date"],
                    "user_id": row["user_id"],
                    "username": row["username"]
                }
                movie_data["reviews"].append(review)

        return movie_data

    def get_by_user(self, user_id):
        """М:1 - Вивести користувача з вложеним масивом відгуків"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT u.user_id, u.username,
                       r.review_id, r.review_text, r.review_date, 
                       m.movie_id, m.title, m.release_year
                FROM Users u
                LEFT JOIN Reviews r ON u.user_id = r.user_id
                LEFT JOIN Movies m ON r.movie_id = m.movie_id
                WHERE u.user_id = %s
                ORDER BY r.review_date DESC
            """, (user_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        user_data = {
            "user_id": rows[0]["user_id"],
            "username": rows[0]["username"],
            "reviews": []
        }

        # Додаємо всі відгуки у вложений масив
        for row in rows:
            if row["review_id"]:  # Перевіряємо, чи є відгук
                review = {
                    "review_id": row["review_id"],
                    "review_text": row["review_text"],
                    "review_date": row["review_date"],
                    "movie_id": row["movie_id"],
                    "movie_title": row["title"],
                    "release_year": row["release_year"]
                }
                user_data["reviews"].append(review)

        return user_data
