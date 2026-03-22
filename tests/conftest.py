import pytest
import asyncio
from fastapi.testclient import TestClient
from main import app
from core.config import settings

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def sample_text_file():
    """Возвращает байты простого текстового файла"""
    content = "житель жителем\nдом дома\nжитель"
    return content.encode('utf-8')

@pytest.fixture
def sample_text_file_with_empty_lines():
    content = "житель жителем\n\nдом\nжитель\n"
    return content.encode('utf-8')

@pytest.fixture
def expected_stats():
    """Ожидаемая статистика для sample_text_file"""
    return {
        'житель': {'total': 3, 'line_counts': [2, 0, 1]},  # строка 0, строка 2
        'дом':    {'total': 2, 'line_counts': [0, 2, 0]},  # строка 1 два слова
    }