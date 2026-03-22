import openpyxl
from domain.entities import DocumentStats
from infrastructure.excel_generator import ExcelGenerator

def test_excel_generator():
    stats = DocumentStats()
    stats.add_word("житель", 0)
    stats.add_word("житель", 0)
    stats.add_word("житель", 2)
    stats.add_word("дом", 1)
    stats.add_word("дом", 1)
    stats.finalize(3)
    
    excel_bytes = ExcelGenerator.generate(stats)
    wb = openpyxl.load_workbook(excel_bytes)
    ws = wb.active
    
    data = list(ws.values)
    assert data[0] == ("Словоформа", "Общее количество", "Количество по строкам")
    # Порядок слов может быть разным, ищем
    rows = {row[0]: (row[1], row[2]) for row in data[1:]}
    assert rows["житель"] == (3, "2,0,1")
    assert rows["дом"] == (2, "0,2,0")