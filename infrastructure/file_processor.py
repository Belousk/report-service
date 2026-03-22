import re
from pathlib import Path
from typing import AsyncGenerator, Tuple
from infrastructure.normalizer import NormalizerFactory, Normalizer
import aiofiles
import asyncio
import logging

logger = logging.getLogger(__name__)

class FileProcessor:
    def __init__(self, normalizer: Normalizer = None):
        self.normalizer = normalizer or NormalizerFactory.get_normalizer()

    def normalize_word(self, word: str) -> str:
        return self.normalizer.normalize(word)

    async def process_stream(self, file_path: Path) -> AsyncGenerator[Tuple[int, str], None]:
        line_idx = 0
        async with aiofiles.open(file_path, mode='r', encoding='utf-8') as f:
            async for line in f:
                words = line.strip().split()
                for raw_word in words:
                    normalized = self.normalize_word(raw_word)
                    if normalized:
                        yield line_idx, normalized
                line_idx += 1