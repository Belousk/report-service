# Report Service

FastAPI сервис для сбора частотной статистики по словоформам из текстового файла с возвратом результатов в формате Excel.

## Возможности

- Приём текстового файла (от килобайт до гигабайтов) через HTTP.
- Нормализация словоформ (приведение к начальной форме, удаление знаков препинания, цифр).
- Подсчёт количества вхождений каждой словоформы в документе и в каждой строке.
- Выгрузка отчёта в Excel (xlsx) с тремя колонками:
  - Словоформа
  - Общее количество во всём документе
  - Количество в каждой строке (в виде строки, например `0,11,32,0,0,3`)
- Ограничение одновременной обработки (семафор) для устойчивости при высоких нагрузках.
- Асинхронное чтение файлов, поддержка больших объёмов.
- Модульная архитектура (DDD), тестирование.

## Стек технологий

- Python 3.10+
- FastAPI
- Uvicorn
- aiofiles
- openpyxl
- pydantic-settings
- pymorphy2

## Установка и запуск

### 1. Локальный запуск

Клонируйте репозиторий и перейдите в папку проекта:

```bash
git clone <repository-url>
cd report_service
```

Создайте виртуальное окружение и установите зависимости:

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
# или .venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

Запустите приложение:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Сервис будет доступен по адресу: `http://localhost:8000`

### 2. Запуск через Docker

Соберите образ:

```bash
docker build -t report-service .
```

Запустите контейнер:

```bash
docker run -d -p 8000:8000 --name report-service report-service
```

Приложение будет доступно на `http://localhost:8000`

## Использование API

### Endpoint

`POST /public/report/export`

**Параметры:**

- `file` (multipart/form-data) – текстовый файл с расширением `.txt`. Содержимое – строки слов, разделённые пробелами.

**Ответ:**

- В случае успеха: Excel-файл (`.xlsx`) с отчётом.
- В случае ошибки: JSON с описанием.

### Пример через Swagger UI

Откройте в браузере: `http://localhost:8000/docs`. Выберите эндпоинт, загрузите файл и выполните запрос.

### Пример через curl

```bash
curl -X POST "http://localhost:8000/public/report/export" \
     -F "file=@/path/to/your/file.txt" \
     -o report.xlsx
```

### Пример через Python

```python
import requests

url = "http://localhost:8000/public/report/export"
files = {"file": ("test.txt", open("test.txt", "rb"), "text/plain")}
response = requests.post(url, files=files)

if response.status_code == 200:
    with open("report.xlsx", "wb") as f:
        f.write(response.content)
```

## Конфигурация

Настройки задаются через переменные окружения (или `.env` файл). Список доступных параметров в `core/config.py`:

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `MAX_CONCURRENT_PROCESSING` | Максимальное количество одновременно обрабатываемых файлов | 2 |
| `MAX_FILE_SIZE_MB` | Максимальный размер загружаемого файла (МБ) | 1024 |
| `NORMALIZER_LANG` | Язык для нормализации (ru/en) | ru |
| `NORMALIZER_STRATEGY` | Стратегия нормализации (simple / pymorphy2) | simple |
| `CHUNK_SIZE` | Размер буфера чтения файла (байт) | 8192 |
| `DEBUG` | Режим отладки FastAPI | False |

Пример файла `.env`:

```
MAX_CONCURRENT_PROCESSING=3
MAX_FILE_SIZE_MB=2048
NORMALIZER_STRATEGY=pymorphy2
DEBUG=True
```

## Тестирование

Для запуска тестов:

```bash
pip install pytest pytest-asyncio httpx
pytest tests/ -v
```

Все тесты должны успешно проходить (9 тестов).

## Структура проекта (DDD)

```
report_service/
├── api/            # Слой презентации (эндпоинты)
├── application/    # Слой приложения (сервисы)
├── core/           # Конфигурация и общие утилиты
├── domain/         # Доменный слой (сущности)
├── infrastructure/ # Инфраструктурный слой (файловый процессор, Excel)
├── tests/          # Тесты
├── main.py         # Точка входа FastAPI
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Особенности реализации

- **Нормализация словоформ**: используется `pymorphy2` для более точной лемматизации.
- **Потоковая обработка**: файл читается асинхронно построчно, что позволяет обрабатывать большие файлы без перегрузки памяти.
- **Ограничение параллельности**: семафор ограничивает количество одновременно обрабатываемых файлов, предотвращая отказ системы при высокой нагрузке.
- **Временные файлы**: загруженный файл сохраняется во временную директорию, обрабатывается, после чего удаляется.
- **Excel-отчёт**: формируется с помощью openpyxl.
