from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from application.services import ReportService
from core.config import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/public/report", tags=["report"])

@router.post("/export")
async def export_report(file: UploadFile = File(...)):
    """
    Эндпоинт для загрузки текстового файла и получения Excel-отчёта.
    """
    # Проверка размера файла
    file_size = 0
    content = await file.read()
    file_size = len(content)
    if file_size > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {settings.MAX_FILE_SIZE_MB} MB"
        )

    # Проверка расширения (опционально)
    if not file.filename.endswith('.txt'):
        raise HTTPException(
            status_code=400,
            detail="Only .txt files are allowed"
        )

    try:
        service = ReportService()
        excel_data = await service.process_file(content, file.filename)
        # Возвращаем Excel файл
        headers = {
            "Content-Disposition": f"attachment; filename=report_{file.filename.replace('.txt', '')}.xlsx"
        }
        return StreamingResponse(
            iter([excel_data]),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers=headers
        )
    except Exception as e:
        logger.exception("Error processing file")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")