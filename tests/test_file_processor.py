import pytest
from infrastructure.file_processor import FileProcessor
import tempfile
from pathlib import Path

@pytest.mark.asyncio
async def test_normalize_word():
    fp = FileProcessor()
    assert fp.normalize_word("житель") == "житель"
    assert fp.normalize_word("жителем") == "житель"
    assert fp.normalize_word("Житель!") == "житель"
    assert fp.normalize_word("123дом") == "дом"
    assert fp.normalize_word("") is None
    assert fp.normalize_word(",,,") is None

@pytest.mark.asyncio
async def test_process_stream(sample_text_file):
    fp = FileProcessor()
    # Сохраняем во временный файл
    with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
        tmp.write(sample_text_file)
        tmp_path = Path(tmp.name)
    
    try:
        words = []
        async for line_idx, word in fp.process_stream(tmp_path):
            words.append((line_idx, word))
        # Ожидаем: строка0: житель, житель; строка1: дом, дома -> дом; строка2: житель
        expected = [
            (0, "житель"), (0, "житель"),
            (1, "дом"), (1, "дом"),
            (2, "житель")
        ]
        assert words == expected
    finally:
        tmp_path.unlink()