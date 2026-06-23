"""Inventory management service."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from city_petals.models.flower import Flower, FlowerArrangement, FlowerType


@dataclass
class StockEntry:
    flower: Flower
    quantity: int
    reorder_threshold: int = 10

    def is_low_stock(self) -> bool:
        return self.quantity <= self.reorder_threshold

    def is_out_of_stock(self) -> bool:
        return self.quantity <= 0


class InventoryService:
    def __init__(self) -> None:
        self._stock: dict[str, StockEntry] = {}

    def add_stock(self, flower: Flower, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        if flower.name in self._stock:
            self._stock[flower.name].quantity += quantity
        else:
            self._stock[flower.name] = StockEntry(flower=flower, quantity=quantity)

    def remove_stock(self, flower_name: str, quantity: int) -> bool:
        if flower_name not in self._stock:
            return False
        entry = self._stock[flower_name]
        if entry.quantity < quantity:
            return False
        entry.quantity -= quantity
        return True

    def get_stock(self, flower_name: str) -> Optional[StockEntry]:
        return self._stock.get(flower_name)

    def check_availability(self, arrangement: FlowerArrangement) -> list[str]:
        """Returns list of unavailable flower names."""
        unavailable = []
        for flower, qty in arrangement.flowers:
            entry = self._stock.get(flower.name)
            if entry is None or entry.quantity < qty:
                unavailable.append(flower.name)
        return unavailable

    def reserve_for_arrangement(self, arrangement: FlowerArrangement) -> bool:
        unavailable = self.check_availability(arrangement)
        if unavailable:
            return False
        for flower, qty in arrangement.flowers:
            self.remove_stock(flower.name, qty)
        return True

    def get_low_stock_items(self) -> list[StockEntry]:
        return [entry for entry in self._stock.values() if entry.is_low_stock()]

    def get_out_of_stock_items(self) -> list[StockEntry]:
        return [entry for entry in self._stock.values() if entry.is_out_of_stock()]

    def total_items_in_stock(self) -> int:
        return sum(entry.quantity for entry in self._stock.values())

    def get_seasonal_flowers(self) -> list[Flower]:
        return [entry.flower for entry in self._stock.values() if entry.flower.in_season]

    def get_flowers_by_type(self, flower_type: FlowerType) -> list[Flower]:
        return [
            entry.flower
            for entry in self._stock.values()
            if entry.flower.flower_type == flower_type
        ]

    def set_reorder_threshold(self, flower_name: str, threshold: int) -> bool:
        if flower_name not in self._stock:
            return False
        if threshold < 0:
            raise ValueError("Threshold must be non-negative")
        self._stock[flower_name].reorder_threshold = threshold
        return True

    def stock_report(self) -> str:
        lines = ["Inventory Report", "=" * 40]
        for name, entry in sorted(self._stock.items()):
            status = "LOW" if entry.is_low_stock() else "OK"
            lines.append(f"  {name}: {entry.quantity} [{status}]")
        lines.append(f"  Total items: {self.total_items_in_stock()}")
        return "\n".join(lines)
