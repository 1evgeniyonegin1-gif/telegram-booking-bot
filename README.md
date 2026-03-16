# Telegram-бот «Запись на услуги»

Готовый бот для онлайн-записи клиентов на услуги. Подходит для салонов красоты, клиник, автосервисов, студий, репетиторов — любого сервисного бизнеса.

## Возможности

- **Каталог услуг** — клиент выбирает услугу из списка с ценами
- **Инлайн-календарь** — удобный выбор даты прямо в чате
- **Свободные слоты** — бот показывает только доступное время
- **Подтверждение записи** — клиент проверяет детали перед записью
- **Напоминание за час** — автоматическое уведомление перед визитом
- **Уведомления админу** — моментальное сообщение о новой записи
- **Админ-панель** — управление услугами, просмотр записей, статистика
- **Отмена записи** — и клиентом, и админом

## Быстрый старт

### 1. Клонируйте репозиторий

```bash
git clone https://github.com/YOUR_USERNAME/telegram-booking-bot.git
cd telegram-booking-bot
```

### 2. Установите зависимости

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

pip install -r requirements.txt
```

### 3. Настройте переменные окружения

```bash
cp .env.example .env
```

Отредактируйте `.env`:

| Переменная | Описание | Пример |
|---|---|---|
| `BOT_TOKEN` | Токен от @BotFather | `123456:ABC-DEF...` |
| `ADMIN_IDS` | ID администраторов (через запятую) | `123456789,987654321` |
| `WORK_START_HOUR` | Начало рабочего дня | `9` |
| `WORK_END_HOUR` | Конец рабочего дня | `21` |
| `SLOT_DURATION_MIN` | Длительность слота (мин) | `60` |
| `REMINDER_BEFORE_MIN` | За сколько минут напоминать | `60` |

### 4. Запустите бота

```bash
python bot.py
```

## Как это работает

### Для клиента

1. Нажимает **«Записаться»**
2. Выбирает услугу из списка
3. Выбирает дату в инлайн-календаре
4. Выбирает свободное время
5. Подтверждает запись
6. Получает напоминание за час до визита

### Для администратора

Команда `/admin` открывает панель управления:

- **Записи на сегодня** — все записи текущего дня
- **Все записи** — предстоящие записи с возможностью отмены
- **Управление услугами** — добавить, включить/выключить, удалить услуги
- **Статистика** — количество записей, ожидаемый доход

## Структура проекта

```
booking-bot-template/
├── bot.py              # Точка входа
├── config.py           # Настройки из .env
├── db.py               # База данных (SQLite)
├── scheduler.py        # Напоминания
├── handlers/
│   ├── __init__.py     # Регистрация роутеров
│   ├── start.py        # /start, мои записи
│   ├── booking.py      # FSM записи
│   └── admin.py        # Админ-панель
├── keyboards/
│   ├── __init__.py
│   ├── main.py         # Главное меню
│   ├── calendar_kb.py  # Инлайн-календарь
│   ├── time_kb.py      # Выбор времени
│   └── admin_kb.py     # Админ-клавиатуры
├── requirements.txt
├── .env.example
└── .gitignore
```

## Кастомизация

### Изменить услуги

При первом запуске создаются демо-услуги. Измените их через админ-панель (`/admin` → «Управление услугами») или отредактируйте в `db.py` → `init_db()`.

### Изменить рабочие часы

В `.env` файле:
```
WORK_START_HOUR=10
WORK_END_HOUR=20
SLOT_DURATION_MIN=30
```

### Изменить тексты

Все тексты бота собраны в `config.py` → словарь `TEXTS`. Просто замените на свои.

## Деплой на сервер (VPS)

### Через systemd (рекомендуется)

```bash
sudo nano /etc/systemd/system/booking-bot.service
```

```ini
[Unit]
Description=Telegram Booking Bot
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/booking-bot
ExecStart=/opt/booking-bot/venv/bin/python bot.py
Restart=always
RestartSec=10
EnvironmentFile=/opt/booking-bot/.env

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable booking-bot
sudo systemctl start booking-bot
```

### Через Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "bot.py"]
```

```bash
docker build -t booking-bot .
docker run -d --env-file .env --name booking-bot booking-bot
```

## Технологии

- **Python 3.10+**
- **aiogram 3.x** — современный async-фреймворк для Telegram
- **aiosqlite** — асинхронная работа с SQLite
- **FSM (Finite State Machine)** — пошаговый процесс записи

## Лицензия

MIT
