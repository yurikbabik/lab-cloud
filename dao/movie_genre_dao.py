from config.db_config import db_cursor


class MovieGenreDAO:
    def get_all(self):
        """Вивести всі зв'язки фільм-жанр"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT mg.*, m.title, g.genre_name
                FROM MovieGenres mg
                LEFT JOIN Movies m ON mg.movie_id = m.movie_id
                LEFT JOIN Genres g ON mg.genre_id = g.genre_id
            """)
            data = cursor.fetchall()
        return data

    def get_by_ids(self, movie_id, genre_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT mg.*, m.title, g.genre_name
                FROM MovieGenres mg
                LEFT JOIN Movies m ON mg.movie_id = m.movie_id
                LEFT JOIN Genres g ON mg.genre_id = g.genre_id
                WHERE mg.movie_id = %s AND mg.genre_id = %s
            """, (movie_id, genre_id))
            data = cursor.fetchone()
        return data

    def create(self, movie_genre):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO MovieGenres (movie_id, genre_id) VALUES (%s, %s)",
                (movie_genre["movie_id"], movie_genre["genre_id"])
            )
        return True

    def update(self, movie_id, genre_id, movie_genre):
        """Оновити жанр фільму (замінити на новий жанр)"""
        with db_cursor() as cursor:
            # Видалити старий зв'язок
            cursor.execute("DELETE FROM MovieGenres WHERE movie_id = %s AND genre_id = %s", (movie_id, genre_id))
            if cursor.rowcount == 0:
                return 0
            # Додати новий зв'язок
            cursor.execute(
                "INSERT INTO MovieGenres (movie_id, genre_id) VALUES (%s, %s)",
                (movie_id, movie_genre["genre_id"])
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, movie_id, genre_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM MovieGenres WHERE movie_id = %s AND genre_id = %s", (movie_id, genre_id))
            rows_affected = cursor.rowcount
        return rows_affected
