# Netflix REST API в AWS

REST API на Flask для бази фільмів: фільми, режисери, актори, жанри, користувачі, рейтинги, відгуки.
Запакований у Docker, розгортається в AWS через Terraform, автоматично масштабується від 1 до 4 контейнерів.

**Публічна адреса:** `http://netflix-api-1792690363.eu-north-1.elb.amazonaws.com`

## Схема

```
Інтернет ──80──> Балансувальник (ALB) ──8080──> ECS Fargate, 1-4 контейнери ──3306──> RDS MySQL 8.4
                                                (публічна підмережа)              (приватна підмережа)
                        ECS Fargate:
                        ├── образ із ECR
                        ├── пароль бази із SSM Parameter Store
                        └── логи у CloudWatch
```

## Структура

| Шлях | Що там |
|---|---|
| `app.py` | Створення Flask-застосунку, `/health` |
| `routes/`, `services/`, `dao/` | Три шари: HTTP, логіка, SQL-запити |
| `config/db_config.py` | Підключення до бази зі змінних середовища |
| `init_db.py`, `sql/` | Створення таблиць і тестових даних при старті |
| `tests/` | Тести, база для них не потрібна |
| `Dockerfile`, `compose.yaml` | Образ і локальний запуск разом із MySQL |
| `terraform/` | Уся інфраструктура AWS |
| `loadtest/` | Сценарій навантажувального тесту для k6 |
| `docs/` | [Масштабування](docs/AUTOSCALING.md), [навантажувальний тест](docs/LOADTEST.md) |

## Локальний запуск

```bash
cp .env.example .env        # і вписати власні паролі
docker compose up --build
```

API: <http://localhost:8080>. `docker compose down` зберігає дані, `docker compose down -v` стирає.

## Розгортання в AWS

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars   # і вписати пошту та пароль
terraform init
terraform apply
```

Далі зібрати образ і надіслати його в ECR (з кореня репозиторію):

```bash
ECR=$(terraform -chdir=terraform output -raw ecr_url)
REGION=$(terraform -chdir=terraform output -raw region)
aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin ${ECR%%/*}
docker build --platform linux/amd64 -t $ECR:v1 .
docker push $ECR:v1
```

Сервіс запустить образ сам за кілька хвилин. Адреса: `terraform -chdir=terraform output -raw app_url`.

Видалити все: `terraform destroy`.

## Ендпоінти

Для кожного ресурсу є `GET /`, `GET /<id>`, `POST /`, `PUT /<id>`, `DELETE /<id>`:
`/movies`, `/directors`, `/actors`, `/genres`, `/users`, `/ratings`, `/reviews`, `/descriptions`, `/facts`.

| Запит | Що повертає |
|---|---|
| `GET /movies/?year=2023`, `GET /movies/?title=Inception` | Пошук фільмів |
| `GET /reviews/?limit=20` | Останні відгуки, не більше 100 |
| `GET /directors/?country=USA` | Режисери за країною |
| `GET /movies/<id>/actors`, `/genres`, `/ratings`, `/reviews` | Фільм із вкладеним списком |
| `GET /directors/<id>/movies`, `/actors/<id>/movies`, `/genres/<id>/movies` | Фільми режисера, актора, жанру |
| `GET /users/<id>/ratings`, `/users/<id>/reviews` | Оцінки й відгуки користувача |
| `/movie-actors/<movie_id>/<actor_id>`, `/movie-genres/<movie_id>/<genre_id>` | Зв'язки M:M |

## Тести

```bash
pip install -r requirements.txt
python -m unittest discover tests
```
