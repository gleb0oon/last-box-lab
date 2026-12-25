"""Бизнес-логика магазина: остатки и резервы."""


class ShopError(Exception):
    def __init__(self, status: int, code: str) -> None:
        super().__init__(code)
        self.status = status
        self.code = code


class Shop:
    def __init__(self, stock: dict[str, int]) -> None:
        self._available = dict(stock)
        self._active: dict[str, tuple[str, int]] = {}
        self._used_ids: set[str] = set()

    def reserve(self, reservation_id: str, sku: str, quantity: int) -> None:
        # Порядок проверок задан условием.
        if reservation_id in self._used_ids:
            raise ShopError(409, "duplicate_id")
        if sku not in self._available:
            raise ShopError(404, "unknown_sku")
        if quantity < 1:
            raise ShopError(422, "invalid_quantity")
        if quantity > self._available[sku]:
            raise ShopError(409, "insufficient_stock")

        self._available[sku] -= quantity
        self._active[reservation_id] = (sku, quantity)
        self._used_ids.add(reservation_id)

    def cancel(self, reservation_id: str) -> None:
        if reservation_id not in self._active:
            raise ShopError(404, "not_active")
        sku, quantity = self._active.pop(reservation_id)
        self._available[sku] += quantity

    def state(self) -> dict:
        return {
            "available": dict(self._available),
            "active_ids": sorted(self._active),
        }
import os
