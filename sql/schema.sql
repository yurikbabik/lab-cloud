-- Схема бази. Виконується при кожному старті (init_db.py), тому скрізь IF NOT EXISTS.

CREATE TABLE IF NOT EXISTS Directors (
    director_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name   VARCHAR(150) NOT NULL,
    birth_date  DATE NULL,
    country     VARCHAR(80) NULL
);

CREATE TABLE IF NOT EXISTS Actors (
    actor_id    INT AUTO_INCREMENT PRIMARY KEY,
    full_name   VARCHAR(150) NOT NULL,
    birth_date  DATE NULL,
    nationality VARCHAR(80) NULL
);

CREATE TABLE IF NOT EXISTS Genres (
    genre_id   INT AUTO_INCREMENT PRIMARY KEY,
    genre_name VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS Users (
    user_id  INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email    VARCHAR(150) NOT NULL UNIQUE
);

-- Видалили режисера - фільм лишається, але без режисера
CREATE TABLE IF NOT EXISTS Movies (
    movie_id         INT AUTO_INCREMENT PRIMARY KEY,
    title            VARCHAR(200) NOT NULL,
    release_year     SMALLINT NOT NULL,
    director_id      INT NULL,
    duration_minutes SMALLINT NULL,
    country          VARCHAR(80) NULL,
    FOREIGN KEY (director_id) REFERENCES Directors (director_id) ON DELETE SET NULL
);

-- Видалили фільм - разом із ним зникає все, що до нього належить
CREATE TABLE IF NOT EXISTS Descriptions (
    description_id INT AUTO_INCREMENT PRIMARY KEY,
    movie_id       INT NOT NULL UNIQUE,
    synopsis       TEXT NOT NULL,
    FOREIGN KEY (movie_id) REFERENCES Movies (movie_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Facts (
    fact_id   INT AUTO_INCREMENT PRIMARY KEY,
    movie_id  INT NOT NULL,
    fact_text TEXT NOT NULL,
    FOREIGN KEY (movie_id) REFERENCES Movies (movie_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Ratings (
    rating_id    INT AUTO_INCREMENT PRIMARY KEY,
    movie_id     INT NOT NULL,
    user_id      INT NOT NULL,
    rating_value DECIMAL(3, 1) NOT NULL,
    rating_date  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (rating_value BETWEEN 0 AND 10),
    FOREIGN KEY (movie_id) REFERENCES Movies (movie_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES Users (user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Reviews (
    review_id   INT AUTO_INCREMENT PRIMARY KEY,
    movie_id    INT NOT NULL,
    user_id     INT NOT NULL,
    review_text TEXT NOT NULL,
    review_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (movie_id) REFERENCES Movies (movie_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES Users (user_id) ON DELETE CASCADE
);

-- Стикувальні таблиці (M:M)
CREATE TABLE IF NOT EXISTS MovieActors (
    movie_id  INT NOT NULL,
    actor_id  INT NOT NULL,
    role_name VARCHAR(150) NULL,
    PRIMARY KEY (movie_id, actor_id),
    FOREIGN KEY (movie_id) REFERENCES Movies (movie_id) ON DELETE CASCADE,
    FOREIGN KEY (actor_id) REFERENCES Actors (actor_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieGenres (
    movie_id INT NOT NULL,
    genre_id INT NOT NULL,
    PRIMARY KEY (movie_id, genre_id),
    FOREIGN KEY (movie_id) REFERENCES Movies (movie_id) ON DELETE CASCADE,
    FOREIGN KEY (genre_id) REFERENCES Genres (genre_id) ON DELETE CASCADE
);
