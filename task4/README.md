## Простий багатосервісний застосунок з Docker Compose

**Сервіси:**
- **web**: Flask застосунок (Python), який зберігає лічильник звернень у Redis.
- **redis**: офіційний Redis образ (`redis:7-alpine`), дані зберігаються в volume.

### Структура
```
lab-4/
├─ app/
│  ├─ app.py
│  ├─ Dockerfile
│  └─ requirements.txt
├─ docker-compose.yml
└─ .dockerignore
```

### Підготовка
- Потрібні встановлені: Docker Desktop та Docker Compose (входить до Docker Desktop).

### Запуск
1) Побудувати та запустити всі сервіси:
```bash
docker compose up --build
```
Веб-додаток буде доступний на `http://localhost:5000/`

2) Фонова робота (detached mode):
```bash
docker compose up -d --build
```

За замовчуванням веб доступний на `http://localhost:8080/` (порт на хості), всередині контейнера — 5000.

### Перевірка
- Сторінка з лічильником:
  - `http://localhost:8080/` — показує кількість звернень (зберігається в Redis)
- Перевірка стану:
  - `http://localhost:8080/health` — повертає JSON зі статусом

### Healthchecks і порядок старту
- `redis` має healthcheck (`redis-cli ping`)
- `web` має healthcheck (TCP до `127.0.0.1:5000`)
- `web` залежить від `redis` через `depends_on: condition: service_healthy`, а також додатково чекає готовність Redis всередині застосунку за допомогою змінних:
  - `REDIS_WAIT_ATTEMPTS=30`
  - `REDIS_WAIT_DELAY=0.5`

### Логи
```bash
docker compose logs -f web
docker compose logs -f redis
```

### Зупинка і очищення
- Зупинити контейнери:
```bash
docker compose down
```
- Зупинити і видалити дані Redis (volume):
```bash
docker compose down -v
```

### Корисні команди
- Перезапустити лише веб-сервіс після змін у коді:
```bash
docker compose up -d --build web
```
- Увійти всередину контейнера веб:
```bash
docker exec -it lab4-web /bin/sh
```

### Якщо `localhost` зайнятий або “лежить”
- Перевірити контейнери:
```bash
docker compose ps
```
- Подивитись, хто слухає порт 8080 або 5000:
```bash
sudo lsof -i :8080
sudo lsof -i :5000
```
- Змінити порт хоста на інший, наприклад 8090, без редагування файлів:
```bash
WEB_PORT=8090 docker compose up -d --build
open http://localhost:8090/
```
- Можна так само змінити публічний порт Redis:
```bash
REDIS_PORT_PUBLIC=6380 docker compose up -d
```

### Як це працює
- `docker-compose.yml` описує 2 сервіси: `web` і `redis`. `web` залежить від `redis` та отримує його адресу через змінні оточення.
- Flask застосунок (`app/app.py`) підключається до Redis (хост `redis`, порт `6379`), інкрементує ключ `hits` і показує кількість звернень.


