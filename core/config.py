from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import Optional

class Settings(BaseSettings):
    APP_NAME: str = "Report Service"
    DEBUG: bool = False
    NORMALIZER_LANG: str = "ru"
    NORMALIZER_STRATEGY: str = "pymorphy2"
    MAX_CONCURRENT_PROCESSING: int = 2   # максимальное количество параллельно обрабатываемых файлов
    MAX_FILE_SIZE_MB: int = 1024         # максимальный размер файла в МБ (1 ГБ)
    MAX_LINES: int = 1_000_000           # максимальное количество строк
    CHUNK_SIZE: int = 8192               # размер буфера чтения

    model_config = ConfigDict(env_file=".env")

settings = Settings()