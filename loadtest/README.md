# Навантажувальний тест

Потрібен [k6](https://grafana.com/docs/k6/latest/set-up/install-k6/). Запуск з кореня репозиторію, триває 10 хвилин:

```bash
k6 run -e BASE_URL=http://АДРЕСА_БАЛАНСУВАЛЬНИКА loadtest/scenario.js
```

- `BASE_URL` - адреса сервісу: `terraform -chdir=terraform output -raw app_url`
- `USERS` - кількість користувачів на сталому навантаженні, за замовчуванням 400: `-e USERS=100`

Підсумкова таблиця виводиться в термінал і зберігається у `loadtest/result.md`.
