from fastapi import APIRouter, HTTPException

from ..db import get_conn
from ..schemas import ClientIn

router = APIRouter(prefix="/api/clients", tags=["clients"])

FIELDS = ("name", "inn", "kpp", "address", "bank", "bik", "account", "email", "phone")


@router.get("")
def list_clients():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM clients ORDER BY name").fetchall()
    return [dict(r) for r in rows]


@router.post("")
def create_client(client: ClientIn):
    if not client.name.strip():
        raise HTTPException(400, "Укажите название клиента")
    values = [getattr(client, f) for f in FIELDS]
    with get_conn() as conn:
        cursor = conn.execute(
            f"INSERT INTO clients ({', '.join(FIELDS)}) "
            f"VALUES ({', '.join('?' for _ in FIELDS)})",
            values,
        )
        row = conn.execute(
            "SELECT * FROM clients WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return dict(row)


@router.put("/{client_id}")
def update_client(client_id: int, client: ClientIn):
    values = [getattr(client, f) for f in FIELDS]
    with get_conn() as conn:
        cursor = conn.execute(
            f"UPDATE clients SET {', '.join(f + ' = ?' for f in FIELDS)} WHERE id = ?",
            [*values, client_id],
        )
        if cursor.rowcount == 0:
            raise HTTPException(404, "Клиент не найден")
        row = conn.execute(
            "SELECT * FROM clients WHERE id = ?", (client_id,)
        ).fetchone()
    return dict(row)


@router.delete("/{client_id}")
def delete_client(client_id: int):
    with get_conn() as conn:
        cursor = conn.execute("DELETE FROM clients WHERE id = ?", (client_id,))
        if cursor.rowcount == 0:
            raise HTTPException(404, "Клиент не найден")
    return {"ok": True}
