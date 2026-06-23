"""Delivery management service."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, time, timedelta
from enum import Enum
from typing import Optional

from city_petals.models.customer import Address
from city_petals.models.order import DeliverySpeed, Order, OrderStatus


class DeliveryZone(Enum):
    DOWNTOWN = "downtown"
    MIDTOWN = "midtown"
    UPTOWN = "uptown"
    SUBURBS = "suburbs"
    OUTER = "outer"


ZONE_SURCHARGES = {
    DeliveryZone.DOWNTOWN: 0.0,
    DeliveryZone.MIDTOWN: 2.0,
    DeliveryZone.UPTOWN: 3.0,
    DeliveryZone.SUBURBS: 5.0,
    DeliveryZone.OUTER: 8.0,
}

ZONE_ZIP_PREFIXES = {
    "100": DeliveryZone.DOWNTOWN,
    "101": DeliveryZone.MIDTOWN,
    "102": DeliveryZone.UPTOWN,
    "103": DeliveryZone.SUBURBS,
    "104": DeliveryZone.OUTER,
}


@dataclass
class DeliverySlot:
    slot_date: date
    start_time: time
    end_time: time
    max_deliveries: int = 10
    current_deliveries: int = 0

    def is_available(self) -> bool:
        return self.current_deliveries < self.max_deliveries

    def book(self) -> bool:
        if not self.is_available():
            return False
        self.current_deliveries += 1
        return True

    def availability_pct(self) -> float:
        if self.max_deliveries == 0:
            return 0.0
        return (1 - self.current_deliveries / self.max_deliveries) * 100

    def label(self) -> str:
        return (
            f"{self.slot_date.isoformat()} "
            f"{self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}"
        )


class DeliveryService:
    def __init__(self) -> None:
        self._slots: list[DeliverySlot] = []
        self._active_deliveries: dict[str, Order] = {}

    def add_slot(self, slot: DeliverySlot) -> None:
        self._slots.append(slot)

    def get_available_slots(self, target_date: date) -> list[DeliverySlot]:
        return [
            slot
            for slot in self._slots
            if slot.slot_date == target_date and slot.is_available()
        ]

    def determine_zone(self, address: Address) -> Optional[DeliveryZone]:
        prefix = address.zip_code[:3]
        return ZONE_ZIP_PREFIXES.get(prefix)

    def zone_surcharge(self, zone: DeliveryZone) -> float:
        return ZONE_SURCHARGES[zone]

    def calculate_delivery_cost(
        self, address: Address, speed: DeliverySpeed
    ) -> Optional[float]:
        zone = self.determine_zone(address)
        if zone is None:
            return None
        from city_petals.models.order import DELIVERY_FEES

        base_fee = DELIVERY_FEES[speed]
        surcharge = self.zone_surcharge(zone)
        return base_fee + surcharge

    def schedule_delivery(self, order: Order, slot: DeliverySlot) -> bool:
        if not slot.is_available():
            return False
        if order.status == OrderStatus.CANCELLED:
            return False
        slot.book()
        self._active_deliveries[order.order_id] = order
        order.scheduled_delivery = slot.slot_date
        return True

    def complete_delivery(self, order_id: str) -> bool:
        if order_id not in self._active_deliveries:
            return False
        order = self._active_deliveries[order_id]
        order.status = OrderStatus.DELIVERED
        del self._active_deliveries[order_id]
        return True

    def get_active_deliveries(self) -> list[Order]:
        return list(self._active_deliveries.values())

    def can_deliver_same_day(self, address: Address) -> bool:
        zone = self.determine_zone(address)
        if zone is None:
            return False
        return zone in (DeliveryZone.DOWNTOWN, DeliveryZone.MIDTOWN)

    def estimated_delivery_window(
        self, zone: DeliveryZone, speed: DeliverySpeed
    ) -> timedelta:
        base_hours = {
            DeliverySpeed.SAME_DAY: 2,
            DeliverySpeed.EXPRESS: 4,
            DeliverySpeed.STANDARD: 8,
        }
        zone_multiplier = {
            DeliveryZone.DOWNTOWN: 1.0,
            DeliveryZone.MIDTOWN: 1.2,
            DeliveryZone.UPTOWN: 1.5,
            DeliveryZone.SUBURBS: 2.0,
            DeliveryZone.OUTER: 2.5,
        }
        hours = base_hours[speed] * zone_multiplier[zone]
        return timedelta(hours=hours)

    def daily_capacity(self, target_date: date) -> int:
        slots = [s for s in self._slots if s.slot_date == target_date]
        return sum(s.max_deliveries - s.current_deliveries for s in slots)
