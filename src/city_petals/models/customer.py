"""Customer model."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass
class Address:
    street: str
    city: str
    state: str
    zip_code: str
    apartment: str = ""

    def full_address(self) -> str:
        parts = [self.street]
        if self.apartment:
            parts.append(f"Apt {self.apartment}")
        parts.append(f"{self.city}, {self.state} {self.zip_code}")
        return ", ".join(parts)

    def is_valid(self) -> bool:
        return bool(
            self.street.strip()
            and self.city.strip()
            and self.state.strip()
            and len(self.zip_code) == 5
            and self.zip_code.isdigit()
        )


@dataclass
class Customer:
    customer_id: str
    name: str
    email: str
    phone: str
    address: Address
    loyalty_points: int = 0
    member_since: date = field(default_factory=date.today)
    vip: bool = False
    order_history: list[str] = field(default_factory=list)

    def add_loyalty_points(self, points: int) -> None:
        if points < 0:
            raise ValueError("Cannot add negative points")
        self.loyalty_points += points

    def redeem_points(self, points: int) -> bool:
        if points < 0:
            raise ValueError("Cannot redeem negative points")
        if points > self.loyalty_points:
            return False
        self.loyalty_points -= points
        return True

    def loyalty_tier(self) -> str:
        if self.loyalty_points >= 1000:
            return "gold"
        elif self.loyalty_points >= 500:
            return "silver"
        elif self.loyalty_points >= 100:
            return "bronze"
        return "standard"

    def is_eligible_for_vip(self) -> bool:
        return self.loyalty_points >= 1000 or len(self.order_history) >= 20

    def add_order(self, order_id: str) -> None:
        self.order_history.append(order_id)

    def total_orders(self) -> int:
        return len(self.order_history)

    def display_name(self) -> str:
        tier = self.loyalty_tier()
        if tier != "standard":
            return f"{self.name} [{tier.upper()}]"
        return self.name
