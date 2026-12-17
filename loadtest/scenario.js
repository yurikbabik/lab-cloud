// Сценарій "мало записів, багато читань": 1 створення відгуку на 9 читань.
// Запуск: k6 run -e BASE_URL=http://АДРЕСА loadtest/scenario.js
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = (__ENV.BASE_URL || 'http://localhost:8080').replace(/\/+$/, '');
const USERS = Number(__ENV.USERS || 400); // N - користувачів на сталому навантаженні

export const options = {
  stages: [
    { duration: '3m', target: USERS }, // наростання
    { duration: '5m', target: USERS }, // стале навантаження
    { duration: '2m', target: 0 },     // спад
  ],
  thresholds: {
    http_req_failed: ['rate<0.01'],
    checks: ['rate>0.99'],
  },
  summaryTrendStats: ['avg', 'p(50)', 'p(95)', 'p(99)', 'max'],
};

// Виконується один раз: дізнаємося, які фільми й користувачі є в базі
export function setup() {
  const ids = (path, key) => {
    const response = http.get(`${BASE_URL}${path}`);
    if (response.status !== 200) throw new Error(`${path}: HTTP ${response.status}`);
    const list = response.json().map((item) => item[key]);
    if (list.length === 0) throw new Error(`${path}: порожній список`);
    return list;
  };
  return { movies: ids('/movies/', 'movie_id'), users: ids('/users/', 'user_id') };
}

const random = (list) => list[Math.floor(Math.random() * list.length)];

// name об'єднує адреси з різними id в один рядок статистики
function get(path, name) {
  const response = http.get(`${BASE_URL}${path}`, { tags: { name } });
  check(response, { 'читання: 200': (r) => r.status === 200 });
  sleep(0.5 + Math.random()); // людина читає сторінку 0.5-1.5 с
  return response;
}

const list = () => get('/reviews/?limit=20', 'GET /reviews/');
const review = (id) => get(`/reviews/${id}`, 'GET /reviews/:id');
const author = (id) => get(`/users/${id}`, 'GET /users/:id');

export default function (data) {
  const userId = random(data.users);

  // 1 запис
  const created = http.post(
    `${BASE_URL}/reviews/`,
    JSON.stringify({ movie_id: random(data.movies), user_id: userId, review_text: 'k6 load test' }),
    { headers: { 'Content-Type': 'application/json' }, tags: { name: 'POST /reviews/' } },
  );
  const ok = check(created, { 'запис: 201': (r) => r.status === 201 });
  sleep(0.5 + Math.random());
  if (!ok) return;

  // 9 читань
  review(created.json().review_id); // щойно створений
  author(userId);
  for (let i = 0; i < 3; i++) {
    const page = list();
    if (page.status !== 200) continue;
    const item = random(page.json());
    review(item.review_id);
    if (i === 0) author(item.user_id); // автор чужого відгуку
  }
}

// Підсумок у готовому вигляді для docs/LOADTEST.md
export function handleSummary(data) {
  const m = data.metrics;
  const t = m.http_req_duration.values;
  const ms = (value) => `${Math.round(value)} мс`;
  const report = `| Показник | Значення |
|---|---|
| Користувачів (N) | ${USERS} |
| Усього запитів | ${m.http_reqs.values.count} |
| Запитів за секунду, у середньому | ${m.http_reqs.values.rate.toFixed(1)} |
| Частка помилок | ${(m.http_req_failed.values.rate * 100).toFixed(2)}% |
| Латентність p50 | ${ms(t['p(50)'])} |
| Латентність p95 | ${ms(t['p(95)'])} |
| Латентність p99 | ${ms(t['p(99)'])} |
`;
  return { stdout: `\n${report}\n`, 'loadtest/result.md': report };
}
