# API testing with Python

Тестовый фреймворк для проекта.

В качестве проекта
[JSONPlaceholder](https://jsonplaceholder.typicode.com/).

## Что проверяется

- Получение поста по ID и фильтрация постов по пользователю.
- Создание поста и содержимое ответа.
- Соответствие ответа JSON Schema.
- Передача URL, параметров, тела запроса и таймаута HTTP-клиентом.
- Обработка HTTP-ошибок и ошибок соединения.
- Загрузка конфигурации и переопределение настроек через окружение.
- Маскирование чувствительных заголовков с помощью property-based теста.
- Настройки повторных запросов.

## Архитектура

Тесты сервисного слоя используют следующую цепочку:

`PostsService → ApiClient → HTTP-сессия`

`PostsService` работает с постами и преобразует ответы в модель `Post`.
`ApiClient` выполняет HTTP-запросы, пишет диагностические сообщения
и передаёт ошибки вызывающему коду.

В API-тестах используется `requests.Session`.
В unit-тестах сессия заменяется на `FakeSession`, поэтому обращения
к внешнему сервису не выполняются.

Контракты сессии и ответа описаны через `typing.Protocol`.

## Структура

```text
clients/       HTTP-клиент
configs/       Настройки окружений
mocks/         Подмены HTTP-сессии и ответа
models/        Модель поста и преобразование данных
protocols/     Контракты сессии и ответа
schemas/       JSON Schema ответа API
services/      Операции с постами
tests/
    api/       Тесты внешнего API
    unit/      Unit-тесты
utils/         Конфигурация, retries и вспомогательные функции
```

## Установка

Из корня репозитория:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Для Windows PowerShell активация окружения:

```powershell
.venv\Scripts\Activate.ps1
```

## Запуск тестов

Локальные тесты, включая проверки конфигурации:

```bash
python -m pytest --ignore=tests/api -q
```

Тесты внешнего API — требуется доступ к интернету:

```bash
python -m pytest tests/api -q
```

Весь набор:

```bash
python -m pytest -q
```

## Конфигурация

Файл настроек — `configs/config.json`.

Переменные окружения:

| Переменная | Назначение | По умолчанию |
|---|---|---|
| `TEST_ENV` | Выбор окружения из конфигурации | `stage` |
| `API_TIMEOUT` | Таймаут HTTP-запроса в секундах | Значение окружения |


## Проверки качества

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy
```