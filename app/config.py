from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "storage" / "templates"
GENERATED_DIR = BASE_DIR / "storage" / "generated"
DB_PATH = BASE_DIR / "data" / "app.db"
FRONTEND_DIR = BASE_DIR / "frontend"

DOCX_MEDIA_TYPE = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)
