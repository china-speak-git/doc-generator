import json
import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from ..config import DOCX_MEDIA_TYPE, GENERATED_DIR, TEMPLATES_DIR
from ..db import get_conn
from ..schemas import DocumentIn
from ..services.generator import render_document

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("")
def create_document(payload: DocumentIn):
    with get_conn() as conn:
        template = conn.execute(
            "SELECT * FROM templates WHERE id = ?", (payload.template_id,)
        ).fetchone()
        if template is None:
            raise HTTPException(404, "Шаблон не найден")
        if payload.client_id is not None:
            client = conn.execute(
                "SELECT id FROM clients WHERE id = ?", (payload.client_id,)
            ).fetchone()
            if client is None:
                raise HTTPException(404, "Клиент не найден")

        template_path = TEMPLATES_DIR / template["filename"]
        if not template_path.exists():
            raise HTTPException(404, "Файл шаблона не найден на диске")

        stored_name = f"{uuid.uuid4().hex}.docx"
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        download_name = f"{template['name']}_{stamp}.docx"

        try:
            render_document(template_path, payload.values, GENERATED_DIR / stored_name)
        except Exception as exc:
            raise HTTPException(400, f"Ошибка генерации: {exc}") from exc

        cursor = conn.execute(
            "INSERT INTO documents "
            "(template_id, client_id, filename, download_name, values_json) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                payload.template_id,
                payload.client_id,
                stored_name,
                download_name,
                json.dumps(payload.values, ensure_ascii=False),
            ),
        )
        document_id = cursor.lastrowid

    return {"id": document_id, "download_name": download_name}


@router.get("")
def list_documents():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT d.id, d.download_name, d.created_at, "
            "t.name AS template_name, c.name AS client_name "
            "FROM documents d "
            "LEFT JOIN templates t ON t.id = d.template_id "
            "LEFT JOIN clients c ON c.id = d.client_id "
            "ORDER BY d.id DESC"
        ).fetchall()
    return [dict(r) for r in rows]


@router.get("/{document_id}/download")
def download_document(document_id: int):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT filename, download_name FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(404, "Документ не найден")
    path = GENERATED_DIR / row["filename"]
    if not path.exists():
        raise HTTPException(404, "Файл документа не найден на диске")
    return FileResponse(
        path, media_type=DOCX_MEDIA_TYPE, filename=row["download_name"]
    )
