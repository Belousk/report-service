import asyncio
import tempfile
import logging
from pathlib import Path
from domain.entities import DocumentStats
from infrastructure.file_processor import FileProcessor
from infrastructure.excel_generator import ExcelGenerator
from infrastructure.normalizer import NormalizerFactory
from core.config import settings

logger = logging.getLogger(__name__)

class ReportService:
    """Сервис для построения отчёта"""

    def __init__(self):
        normalizer = NormalizerFactory.get_normalizer(
            lang=settings.NORMALIZER_LANG,
            strategy=settings.NORMALIZER_STRATEGY
        )
        self.file_processor = FileProcessor(normalizer=normalizer)
        self.excel_generator = ExcelGenerator()
        self.semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_PROCESSING)

    async def process_file(self, file_content: bytes, filename: str) -> bytes:
        """
        Основной метод обработки файла.
        Принимает содержимое файла, сохраняет во временный файл, обрабатывает,
        возвращает байты Excel.
        """
        # Захватываем семафор, чтобы не превысить лимит одновременных обработок
        async with self.semaphore:
            # Создаём временный файл
            with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
                tmp.write(file_content)
                tmp_path = Path(tmp.name)

            try:
                # Обрабатываем файл
                stats = await self._collect_stats(tmp_path)
                # Генерируем Excel
                excel_data = self.excel_generator.generate(stats)
                return excel_data.getvalue()
            finally:
                # Удаляем временный файл
                try:
                    tmp_path.unlink()
                except Exception as e:
                    logger.warning(f"Failed to delete temp file {tmp_path}: {e}")

    async def _collect_stats(self, file_path: Path) -> DocumentStats:
        """Собирает статистику из файла"""
        stats = DocumentStats()
        line_count = 0

        # Читаем файл потоково
        async for line_idx, word in self.file_processor.process_stream(file_path):
            stats.add_word(word, line_idx)
            if line_idx + 1 > line_count:
                line_count = line_idx + 1

        # Завершаем статистику, дополняя нулями для всех строк
        stats.finalize(line_count)
        return stats