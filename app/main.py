from fastapi import FastAPI, HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

# docs_url=None desativa o /docs padrão para servirmos uma versão customizada abaixo.
app = FastAPI(title="API-Pipeline", version="0.1.0", docs_url=None)

# Esconde os selos de versão ("0.1.0") e de especificação ("OAS 3.1") do título.
_HIDE_BADGES_CSS = "<style>.swagger-ui .info .title small { display: none; }</style>"


@app.get("/docs", include_in_schema=False)
def swagger_ui() -> HTMLResponse:
    page = get_swagger_ui_html(openapi_url=app.openapi_url, title=f"{app.title} - Swagger UI")
    html = page.body.decode().replace("</head>", f"{_HIDE_BADGES_CSS}</head>", 1)
    return HTMLResponse(html)


class ItemIn(BaseModel):
    name: str
    price: float


class Item(ItemIn):
    id: int


_items: dict[int, Item] = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/items")
def list_items() -> list[Item]:
    return list(_items.values())


@app.post("/items", status_code=201)
def create_item(data: ItemIn) -> Item:
    item = Item(id=len(_items) + 1, **data.model_dump())
    _items[item.id] = item
    return item


@app.get("/items/{item_id}")
def get_item(item_id: int) -> Item:
    if item_id not in _items:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    return _items[item_id]
