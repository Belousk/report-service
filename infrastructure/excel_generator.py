from openpyxl import Workbook
from io import BytesIO
from typing import Dict, List
from domain.entities import DocumentStats

class ExcelGenerator:
    """Генерация Excel-файла из статистики"""

    @staticmethod
    def generate(stats: DocumentStats) -> BytesIO:
        """
        Создаёт Excel-файл с тремя колонками:
        - словоформа
        - общее количество
        - количество в каждой строке (строка через запятую)
        """
        wb = Workbook()
        ws = wb.active
        ws.title = "Report"
        ws.append(["Словоформа", "Общее количество", "Количество по строкам"])

        for wordform, stat in stats.stats.items():
            # Формируем строку с количествами по строкам
            line_counts_str = ",".join(str(cnt) for cnt in stat.line_counts)
            ws.append([wordform, stat.total_count, line_counts_str])

        # Сохраняем в байтовый поток
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return output