from config.db_config import db_cursor


class DirectorDAO:
    def get_all(self):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Directors")
            data = cursor.fetchall()
        return data

    def get_by_id(self, director_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Directors WHERE director_id = %s", (director_id,))
            data = cursor.fetchone()
        return data

    def get_by_country(self, country):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Directors WHERE country = %s", (country,))
            data = cursor.fetchall()
        return data

    def create(self, director):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO Directors (full_name, birth_date, country) VALUES (%s,%s,%s)",
                (director["full_name"], director.get("birth_date"), director.get("country"))
            )
            director_id = cursor.lastrowid
        return director_id

    def update(self, director_id, director):
        with db_cursor() as cursor:
            cursor.execute(
                "UPDATE Directors SET full_name = %s, birth_date = %s, country = %s WHERE director_id = %s",
                (director["full_name"], director.get("birth_date"), director.get("country"), director_id)
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, director_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM Directors WHERE director_id = %s", (director_id,))
            rows_affected = cursor.rowcount
        return rows_affected

    def get_director_movies(self, director_id):
        """1:M - Вивести режисера з вложеним масивом фільмів"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT d.director_id, d.full_name, d.birth_date, d.country,
                       m.movie_id, m.title, m.release_year, m.duration_minutes
                FROM Directors d
                LEFT JOIN Movies m ON d.director_id = m.director_id
                WHERE d.director_id = %s
            """, (director_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        director_data = {
            "director_id": rows[0]["director_id"],
            "full_name": rows[0]["full_name"],
            "birth_date": rows[0]["birth_date"],
            "country": rows[0]["country"],
            "movies": []
        }

        # Додаємо всі фільми у вложений масив
        for row in rows:
            if row["movie_id"]:  # Перевіряємо, чи є фільм
                movie = {
                    "movie_id": row["movie_id"],
                    "title": row["title"],
                    "release_year": row["release_year"],
                    "duration_minutes": row["duration_minutes"]
                }
                director_data["movies"].append(movie)

        return director_data
