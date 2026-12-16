from config.db_config import db_cursor


class DescriptionDAO:
    def get_all(self):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT d.*, m.title 
                FROM Descriptions d
                LEFT JOIN Movies m ON d.movie_id = m.movie_id
            """)
            data = cursor.fetchall()
        return data

    def get_by_id(self, description_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT d.*, m.title 
                FROM Descriptions d
                LEFT JOIN Movies m ON d.movie_id = m.movie_id
                WHERE d.description_id = %s
            """, (description_id,))
            data = cursor.fetchone()
        return data

    def create(self, description):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO Descriptions (movie_id, synopsis) VALUES (%s, %s)",
                (description["movie_id"], description["synopsis"])
            )
            description_id = cursor.lastrowid
        return description_id

    def update(self, description_id, description):
        with db_cursor() as cursor:
            cursor.execute(
                "UPDATE Descriptions SET movie_id = %s, synopsis = %s WHERE description_id = %s",
                (description["movie_id"], description["synopsis"], description_id)
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, description_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM Descriptions WHERE description_id = %s", (description_id,))
            rows_affected = cursor.rowcount
        return rows_affected

    def get_by_movie(self, movie_id):
        """М:1 - Вивести опис для конкретного фільму"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT d.*, m.title, m.release_year
                FROM Descriptions d
                LEFT JOIN Movies m ON d.movie_id = m.movie_id
                WHERE d.movie_id = %s
            """, (movie_id,))
            data = cursor.fetchone()
        return data
