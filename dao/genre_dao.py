from config.db_config import db_cursor


class GenreDAO:
    def get_all(self):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Genres")
            data = cursor.fetchall()
        return data

    def get_by_id(self, genre_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Genres WHERE genre_id = %s", (genre_id,))
            data = cursor.fetchone()
        return data

    def create(self, genre):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO Genres (genre_name) VALUES (%s)",
                (genre["genre_name"],)
            )
            genre_id = cursor.lastrowid
        return genre_id

    def update(self, genre_id, genre):
        with db_cursor() as cursor:
            cursor.execute(
                "UPDATE Genres SET genre_name = %s WHERE genre_id = %s",
                (genre["genre_name"], genre_id)
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, genre_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM Genres WHERE genre_id = %s", (genre_id,))
            rows_affected = cursor.rowcount
        return rows_affected

    def get_genre_movies(self, genre_id):
        """M:M - Вивести жанр з вложеним масивом фільмів"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT g.genre_id, g.genre_name,
                       m.movie_id, m.title, m.release_year, m.duration_minutes
                FROM Genres g
                LEFT JOIN MovieGenres mg ON g.genre_id = mg.genre_id
                LEFT JOIN Movies m ON mg.movie_id = m.movie_id
                WHERE g.genre_id = %s
            """, (genre_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        genre_data = {
            "genre_id": rows[0]["genre_id"],
            "genre_name": rows[0]["genre_name"],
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
                genre_data["movies"].append(movie)

        return genre_data
