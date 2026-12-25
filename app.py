"""REST API поверх класса Shop."""

import json
import os
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StrictInt, StrictStr

from shop import Shop, ShopError

DEFAULT_CONFIG = Path(__file__).parent / "examples" / "config.json"


class ReservationIn(BaseModel):
    id: StrictStr = Field(pattern=r"^[A-Za-z0-9_-]+$")
    sku: StrictStr
    quantity: StrictInt


def create_app(config_path: str | Path | None = None) -> FastAPI:
    path = config_path or os.getenv("APP_CONFIG") or DEFAULT_CONFIG
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    shop = Shop(config["stock"])
    api = FastAPI(title="Третий ход")

    @api.exception_handler(ShopError)
    async def shop_error(_: Request, error: ShopError) -> JSONResponse:
        return JSONResponse(status_code=error.status, content={"detail": error.code})

    @api.post("/reservations", status_code=201)
    async def create_reservation(body: ReservationIn) -> dict:
        shop.reserve(body.id, body.sku, body.quantity)
        return {"id": body.id}

    @api.delete("/reservations/{reservation_id}", status_code=204)
    async def cancel_reservation(reservation_id: str) -> Response:
        shop.cancel(reservation_id)
        return Response(status_code=204)

    @api.get("/state")
    async def get_state() -> dict:
        return shop.state()

    return api


app = create_app()
