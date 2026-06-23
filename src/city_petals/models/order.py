"""Order model."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from enum import Enum
from typing import Optional

from city_petals.models.customer import Address
from city_petals.models.flower import FlowerArrangement


class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class DeliverySpeed(Enum):
    STANDARD = "standard"
    EXPRESS = "express"
    SAME_DAY = "same_day"


DELIVERY_FEES = {
    DeliverySpeed.STANDARD: 5.99,
    DeliverySpeed.EXPRESS: 12.99,
    DeliverySpeed.SAME_DAY: 19.99,
}


@dataclass
class Order:
    order_id: str
    customer_id: str
    arrangement: FlowerArrangement
    delivery_address: Address
    delivery_speed: DeliverySpeed = DeliverySpeed.STANDARD
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    scheduled_delivery: Optional[date] = None
    special_instructions: str = ""
    gift_note: str = ""
    discount_applied: float = 0.0

    def delivery_fee(self) -> float:
        return DELIVERY_FEES[self.delivery_speed]

    def subtotal(self) -> float:
        return self.arrangement.base_price()

    def total(self) -> float:
        subtotal = self.subtotal()
        discount = subtotal * (self.discount_applied / 100)
        return subtotal - discount + self.delivery_fee()

    def confirm(self) -> bool:
        if self.status != OrderStatus.PENDING:
            return False
        self.status = OrderStatus.CONFIRMED
        return True

    def cancel(self) -> bool:
        if self.status in (OrderStatus.DELIVERED, OrderStatus.CANCELLED):
            return False
        self.status = OrderStatus.CANCELLED
        return True

    def advance_status(self) -> bool:
        transitions = {
            OrderStatus.CONFIRMED: OrderStatus.PREPARING,
            OrderStatus.PREPARING: OrderStatus.OUT_FOR_DELIVERY,
            OrderStatus.OUT_FOR_DELIVERY: OrderStatus.DELIVERED,
        }
        next_status = transitions.get(self.status)
        if next_status is None:
            return False
        self.status = next_status
        return True

    def estimated_delivery_date(self) -> date:
        if self.scheduled_delivery:
            return self.scheduled_delivery
        days_map = {
            DeliverySpeed.STANDARD: 3,
            DeliverySpeed.EXPRESS: 1,
            DeliverySpeed.SAME_DAY: 0,
        }
        return self.created_at.date() + timedelta(days=days_map[self.delivery_speed])

    def is_gift(self) -> bool:
        return bool(self.gift_note)

    def is_overdue(self) -> bool:
        if self.status == OrderStatus.DELIVERED:
            return False
        return date.today() > self.estimated_delivery_date()

    def summary(self) -> str:
        return (
            f"Order {self.order_id}: {self.arrangement.name} "
            f"({self.status.value}) - ${self.total():.2f}"
        )
