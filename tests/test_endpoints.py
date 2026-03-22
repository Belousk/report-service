import pytest
from fastapi.testclient import TestClient
from main import app
from core.config import settings
import io

def test_export_valid_file(client: TestClient, sample_text_file):
    response = client.post(
        "/public/report/export",
        files={"file": ("test.txt", sample_text_file, "text/plain")}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    # Проверяем, что вернулся валидный Excel
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(response.content))
    ws = wb.active
    rows = list(ws.values)
    assert rows[0] == ("Словоформа", "Общее количество", "Количество по строкам")
    # Можно дополнительно проверить данные

def test_export_invalid_extension(client: TestClient):
    response = client.post(
        "/public/report/export",
        files={"file": ("test.csv", b"some content", "text/csv")}
    )
    assert response.status_code == 400
    assert "Only .txt files are allowed" in response.text

def test_export_too_large_file(client: TestClient):
    # Подменяем настройку для теста
    settings.MAX_FILE_SIZE_MB = 0.001  # 1 KB
    large_content = b"x" * 2000  # 2 KB
    response = client.post(
        "/public/report/export",
        files={"file": ("large.txt", large_content, "text/plain")}
    )
    assert response.status_code == 413
    assert "File too large" in response.text
    # Восстанавливаем настройку
    settings.MAX_FILE_SIZE_MB = 1024

def test_export_empty_file(client: TestClient):
    response = client.post(
        "/public/report/export",
        files={"file": ("empty.txt", b"", "text/plain")}
    )
    # Должен вернуть Excel с заголовком и без данных
    assert response.status_code == 200
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(response.content))
    ws = wb.active
    assert len(list(ws.values)) == 1  # только заголовок