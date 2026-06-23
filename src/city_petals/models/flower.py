"""Flower and arrangement models."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class FlowerColor(Enum):
    RED = "red"
    WHITE = "white"
    PINK = "pink"
    YELLOW = "yellow"
    PURPLE = "purple"
    ORANGE = "orange"
    BLUE = "blue"
    MIXED = "mixed"


class FlowerType(Enum):
    ROSE = "rose"
    LILY = "lily"
    TULIP = "tulip"
    SUNFLOWER = "sunflower"
    ORCHID = "orchid"
    DAISY = "daisy"
    CARNATION = "carnation"
    PEONY = "peony"


@dataclass
class Flower:
    name: str
    flower_type: FlowerType
    color: FlowerColor
    price_per_stem: float
    in_season: bool = True
    lifespan_days: int = 7

    def discounted_price(self, discount_pct: float) -> float:
        if discount_pct < 0 or discount_pct > 100:
            raise ValueError("Discount must be between 0 and 100")
        return self.price_per_stem * (1 - discount_pct / 100)

    def is_premium(self) -> bool:
        return self.flower_type in (FlowerType.ORCHID, FlowerType.PEONY)


@dataclass
class FlowerArrangement:
    name: str
    flowers: list[tuple[Flower, int]] = field(default_factory=list)
    vase_included: bool = False
    vase_cost: float = 15.0
    ribbon_message: str = ""

    def add_flower(self, flower: Flower, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        for i, (f, qty) in enumerate(self.flowers):
            if f.name == flower.name:
                self.flowers[i] = (f, qty + quantity)
                return
        self.flowers.append((flower, quantity))

    def remove_flower(self, flower_name: str) -> None:
        self.flowers = [(f, qty) for f, qty in self.flowers if f.name != flower_name]

    def total_stems(self) -> int:
        return sum(qty for _, qty in self.flowers)

    def base_price(self) -> float:
        total = sum(f.price_per_stem * qty for f, qty in self.flowers)
        if self.vase_included:
            total += self.vase_cost
        return total

    def has_premium_flowers(self) -> bool:
        return any(f.is_premium() for f, _ in self.flowers)

    def color_variety(self) -> set[FlowerColor]:
        return {f.color for f, _ in self.flowers}

    def summary(self) -> str:
        lines = [f"Arrangement: {self.name}"]
        for flower, qty in self.flowers:
            lines.append(f"  - {flower.name} x{qty}")
        lines.append(f"  Total: ${self.base_price():.2f}")
        if self.ribbon_message:
            lines.append(f'  Message: "{self.ribbon_message}"')
        return "\n".join(lines)
