# Лабораторна 3: дані з IoT-датчиків на serverless

Емулятор трьох датчиків надсилає вимірювання в AWS. Приймач складає їх у чергу, функція обробляє і записує в базу, окремий запит повертає історію. Постійно запущених контейнерів у хмарі немає.

**Адреса приймача:** `https://0gmzzv9ivl.execute-api.eu-north-1.amazonaws.com/measurements`

```
Емулятор ──POST──> API Gateway ──> Lambda receiver ──> SQS ──> Lambda processor ──> RDS MySQL
                        │                                                              │
Користувач ───GET───────┴────────> Lambda history <────────────────────────────────────┘
```

## Структура

| Шлях | Що там |
|---|---|
| `emulator/` | Емулятор датчиків, [інструкція із запуску](emulator/README.md) |
| `functions/receiver.py` | Приймач: ключ, перевірка полів, запис у чергу |
| `functions/processor.py` | Обробка за типом датчика і запис у базу |
| `functions/history.py` | Історія вимірювань |
| `functions/db.py` | Підключення до бази і схема таблиці |
| `terraform/` | Уся інфраструктура |
| `tests/` | Тести, AWS для них не потрібен |
| `docs/` | [Архітектура](docs/ARCHITECTURE.md), [приймання](docs/INGEST.md), [обробка](docs/PROCESSING.md), [дані](docs/DATA.md) |

## Розгортання

Інфраструктура повністю окрема від лабораторних 1 і 2, зокрема має власну мережу і базу.

```bash
cd lab3/terraform
terraform init
terraform apply
terraform output ingest_url
terraform output -raw api_key
```

Видалення: `terraform destroy` у цій самій папці.

## Запит історії

```bash
curl "https://<АДРЕСА>/sensors/temp-1/history?limit=5"
```

## Тести

```bash
cd lab3
python -m unittest discover tests
```
