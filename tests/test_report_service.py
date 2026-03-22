import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from application.services import ReportService
from domain.entities import DocumentStats
import tempfile
from io import BytesIO
from pathlib import Path


@pytest.mark.asyncio
async def test_process_file(sample_text_file):
    service = ReportService()
    # Заменяем _collect_stats, чтобы не читать реальный файл
    mock_stats = DocumentStats()
    mock_stats.add_word("житель", 0)
    mock_stats.finalize(1)
    
    with patch.object(service, '_collect_stats', new_callable=AsyncMock) as mock_collect:
        mock_collect.return_value = mock_stats
        with patch.object(service.excel_generator, 'generate') as mock_generate:
            mock_generate.return_value = BytesIO(b"fake_excel")
            result = await service.process_file(sample_text_file, "test.txt")
            assert result == b"fake_excel"
            mock_collect.assert_called_once()
            # Проверка, что временный файл был создан и удалён – косвенно через вызов

@pytest.mark.asyncio
async def test_collect_stats(sample_text_file):
    service = ReportService()
    with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
        tmp.write(sample_text_file)
        tmp_path = Path(tmp.name)
    try:
        stats = await service._collect_stats(tmp_path)
        assert stats.total_lines == 3
        assert stats.stats["житель"].total_count == 3
        assert stats.stats["житель"].line_counts == [2, 0, 1]
        assert stats.stats["дом"].total_count == 2
        assert stats.stats["дом"].line_counts == [0, 2, 0]
    finally:
        tmp_path.unlink()