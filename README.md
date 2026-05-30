# Student DocFlow — веб-сервис автоматизации документооборота учебных групп

Проект для курсовой работы по дисциплине «Бэкенд-разработка».

## Стек

- Python 3.12
- FastAPI
- SQLAlchemy 2.0
- PostgreSQL
- Jinja2 templates
- JWT-аутентификация через cookie
- Docker / Docker Compose

## Основной функционал

- регистрация и вход пользователей;
- роли: студент, староста, преподаватель, администратор;
- создание учебных групп и курсов;
- загрузка документов студентами;
- отправка документов на проверку;
- согласование, отклонение или возврат на доработку;
- комментарии к документам;
- журналирование действий;
- веб-интерфейс с межстраничной навигацией;
- REST-like маршруты на FastAPI.

## Быстрый запуск через Docker

```bash
cp .env.example .env
# при необходимости поменяйте значения в .env
# docker-compose по умолчанию читает .env.example, поэтому cp не обязателен

docker compose up --build
```

Открыть приложение:

```text
http://localhost:8000
```

Данные администратора по умолчанию:

```text
email: admin@example.com
password: admin12345
```

При первом запуске создаются:

- администратор;
- группа ИКБО-12-23;
- преподаватель teacher@example.com / teacher12345;
- студент student@example.com / student12345;
- курс «Бэкенд-разработка».

## Локальный запуск без Docker

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows
pip install -r requirements.txt
export DATABASE_URL="sqlite:///./docflow.db"
uvicorn app.main:app --reload
```

## Структура проекта

```text
backend/app/
  core/       настройки, безопасность, зависимости
  db/         подключение к БД
  models/     ORM-модели
  routers/    обработчики HTTP-запросов
  services/   бизнес-логика
  templates/  HTML-представления
  static/     CSS/JS
```

Структура соответствует MVC-подходу:

- Model — `app/models`;
- View — `app/templates`;
- Controller — `app/routers` + `app/services`.

## Основные страницы

- `/login` — вход;
- `/register` — регистрация;
- `/dashboard` — панель пользователя;
- `/documents` — список документов;
- `/documents/new` — загрузка документа;
- `/admin/groups` — управление группами;
- `/admin/courses` — управление курсами;
- `/admin/users` — список пользователей.

## Проверка работоспособности

1. Войти как студент `student@example.com / student12345`.
2. Создать документ и отправить его на проверку.
3. Выйти и войти как преподаватель `teacher@example.com / teacher12345`.
4. Открыть документ, оставить комментарий и утвердить/отклонить его.
5. Войти как администратор и проверить список пользователей, групп и курсов.
