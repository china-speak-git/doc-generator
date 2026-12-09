import json
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from ..config import TEMPLATES_DIR
from ..db import get_conn
from ..services.placeholders import extract_placeholders

router = APIRouter(prefix="/api/templates", tags=["templates"])


def _row_to_dict(row) -> dict:
    return {
        "id": row["id"],
        "name": row["name"],
        "fields": json.loads(row["fields"]),
        "created_at": row["created_at"],
    }


def _unique_name(conn, base: str) -> str:
    """Return base, or 'base (1)', 'base (2)', ... if the name is already taken."""
    taken = {row["name"] for row in conn.execute("SELECT name FROM templates")}
    if base not in taken:
        return base
    number = 1
    while f"{base} ({number})" in taken:
        number += 1
    return f"{base} ({number})"


@router.post("")
async def upload_template(file: UploadFile = File(...)):
    original_name = file.filename or "template.docx"
    if not original_name.lower().endswith(".docx"):
        raise HTTPException(400, "Нужен файл .docx")

    stored_name = f"{uuid.uuid4().hex}.docx"
    path = TEMPLATES_DIR / stored_name
    path.write_bytes(await file.read())

    try:
        fields = extract_placeholders(path)
    except Exception as exc:
        path.unlink(missing_ok=True)
        raise HTTPException(400, f"Не удалось разобрать шаблон: {exc}") from exc

    with get_conn() as conn:
        name = _unique_name(conn, Path(original_name).stem)
        cursor = conn.execute(
            "INSERT INTO templates (name, filename, fields) VALUES (?, ?, ?)",
            (name, stored_name, json.dumps(fields)),
        )
        row = conn.execute(
            "SELECT * FROM templates WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return _row_to_dict(row)


@router.get("")
def list_templates():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM templates ORDER BY id DESC").fetchall()
    return [_row_to_dict(r) for r in rows]


@router.get("/{template_id}")
def get_template(template_id: int):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM templates WHERE id = ?", (template_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(404, "Шаблон не найден")
    return _row_to_dict(row)


@router.delete("/{template_id}")
def delete_template(template_id: int):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT filename FROM templates WHERE id = ?", (template_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(404, "Шаблон не найден")
        conn.execute("DELETE FROM templates WHERE id = ?", (template_id,))
    (TEMPLATES_DIR / row["filename"]).unlink(missing_ok=True)
    return {"ok": True}
