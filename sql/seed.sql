-- Тестові дані. Додаються лише один раз - коли база ще порожня.

INSERT INTO Directors (director_id, full_name, birth_date, country) VALUES
    (1, 'Christopher Nolan', '1970-07-30', 'United Kingdom'),
    (2, 'Bong Joon-ho', '1969-09-14', 'South Korea'),
    (3, 'Greta Gerwig', '1983-08-04', 'USA');

INSERT INTO Actors (actor_id, full_name, birth_date, nationality) VALUES
    (1, 'Leonardo DiCaprio', '1974-11-11', 'American'),
    (2, 'Cillian Murphy', '1976-05-25', 'Irish'),
    (3, 'Song Kang-ho', '1967-01-17', 'South Korean'),
    (4, 'Margot Robbie', '1990-07-02', 'Australian');

INSERT INTO Genres (genre_id, genre_name) VALUES
    (1, 'Sci-Fi'), (2, 'Drama'), (3, 'Thriller'), (4, 'Comedy');

INSERT INTO Users (user_id, username, email) VALUES
    (1, 'olena', 'olena@example.com'),
    (2, 'taras', 'taras@example.com');

INSERT INTO Movies (movie_id, title, release_year, director_id, duration_minutes, country) VALUES
    (1, 'Inception', 2010, 1, 148, 'USA'),
    (2, 'Oppenheimer', 2023, 1, 180, 'USA'),
    (3, 'Parasite', 2019, 2, 132, 'South Korea'),
    (4, 'Barbie', 2023, 3, 114, 'USA');

INSERT INTO MovieActors (movie_id, actor_id, role_name) VALUES
    (1, 1, 'Cobb'), (1, 2, 'Robert Fischer'), (2, 2, 'J. Robert Oppenheimer'),
    (3, 3, 'Kim Ki-taek'), (4, 4, 'Barbie');

INSERT INTO MovieGenres (movie_id, genre_id) VALUES
    (1, 1), (1, 3), (2, 2), (3, 2), (3, 3), (4, 4);

INSERT INTO Descriptions (movie_id, synopsis) VALUES
    (1, 'Команда фахівців проникає у сни, щоб підкинути людині чужу ідею.'),
    (3, 'Бідна родина крок за кроком влаштовується на роботу до багатої.');

INSERT INTO Facts (movie_id, fact_text) VALUES
    (3, 'Перший неангломовний фільм, що отримав Оскар як найкращий фільм.');

INSERT INTO Ratings (movie_id, user_id, rating_value) VALUES
    (1, 1, 9.5), (1, 2, 8.0), (3, 1, 10.0);

INSERT INTO Reviews (movie_id, user_id, review_text) VALUES
    (1, 1, 'Треба дивитися двічі.'), (4, 2, 'Несподівано розумна комедія.');
