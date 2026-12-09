from pydantic import BaseModel


class ClientIn(BaseModel):
    name: str
    inn: str = ""
    kpp: str = ""
    address: str = ""
    bank: str = ""
    bik: str = ""
    account: str = ""
    email: str = ""
    phone: str = ""


class DocumentIn(BaseModel):
    template_id: int
    client_id: int | None = None
    values: dict[str, str] = {}
