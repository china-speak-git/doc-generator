# Генератор документов

Генерирует `.docx` из шаблонов: FastAPI + docxtpl + SQLite, фронтенд на HTML + Tailwind CSS.

## Запуск

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Сайт: http://127.0.0.1:8000, документация API: http://127.0.0.1:8000/docs

## Как пользоваться

1. Загрузите `.docx` шаблон. Плейсхолдеры в нём пишутся так: `{{ client_name }}`.
2. Выберите шаблон, форма построится по найденным плейсхолдерам.
3. Выберите клиента, и поля с совпадающими именами заполнятся его реквизитами
   (`inn` или `client_inn`, `name` или `client_name`, `kpp`, `address`, `bank`, `bik`, `account`, `email`, `phone`).
4. Нажмите «Сгенерировать документ». Файл скачается и появится в списке созданных документов.

Новые поля добавляются прямо в Word: вставьте `{{ имя_поля }}` и загрузите шаблон заново.

## Структура

- `app/` — бэкенд (роуты, SQLite, парсинг и генерация)
- `frontend/` — страница и скрипт
- `storage/templates/`, `storage/generated/` — загруженные шаблоны и готовые документы
- `data/app.db` — база SQLite (создаётся при первом запуске)
