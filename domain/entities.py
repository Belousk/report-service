from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class WordStat:
    """Сущность статистики для одного слова"""
    wordform: str
    total_count: int = 0
    line_counts: List[int] = field(default_factory=list)

    def add_occurrence(self, line_index: int):
        """Добавляет одно вхождение слова в строке line_index"""
        # Расширяем список при необходимости
        if len(self.line_counts) <= line_index:
            self.line_counts.extend([0] * (line_index - len(self.line_counts) + 1))
        self.line_counts[line_index] += 1
        self.total_count += 1

    def ensure_lines(self, total_lines: int):
        """Гарантирует, что список line_counts имеет длину total_lines"""
        if len(self.line_counts) < total_lines:
            self.line_counts.extend([0] * (total_lines - len(self.line_counts)))

@dataclass
class DocumentStats:
    """Агрегат статистики документа"""
    stats: Dict[str, WordStat] = field(default_factory=dict)
    total_lines: int = 0

    def add_word(self, word: str, line_index: int):
        """Добавляет слово в статистику"""
        if word not in self.stats:
            self.stats[word] = WordStat(word)
        self.stats[word].add_occurrence(line_index)

    def finalize(self, total_lines: int):
        """Завершает формирование статистики, дополняя недостающие строки нулями"""
        self.total_lines = total_lines
        for stat in self.stats.values():
            stat.ensure_lines(total_lines)