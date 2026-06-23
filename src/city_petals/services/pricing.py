"""Pricing and discount service."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional

from city_petals.models.customer import Customer
from city_petals.models.flower import FlowerArrangement
from city_petals.models.order import DeliverySpeed


@dataclass
class PromoCode:
    code: str
    discount_pct: float
    min_order_amount: float = 0.0
    max_uses: int = 100
    current_uses: int = 0
    valid_from: Optional[date] = None
    valid_until: Optional[date] = None

    def is_valid(self, order_amount: float) -> bool:
        if self.current_uses >= self.max_uses:
            return False
        if order_amount < self.min_order_amount:
            return False
        today = date.today()
        if self.valid_from and today < self.valid_from:
            return False
        if self.valid_until and today > self.valid_until:
            return False
        return True

    def apply(self) -> float:
        self.current_uses += 1
        return self.discount_pct


class PricingService:
    def __init__(self) -> None:
        self._promo_codes: dict[str, PromoCode] = {}
        self._bulk_threshold: int = 50
        self._bulk_discount_pct: float = 10.0
        self._vip_discount_pct: float = 15.0
        self._seasonal_markup_pct: float = 20.0

    def add_promo_code(self, promo: PromoCode) -> None:
        self._promo_codes[promo.code.upper()] = promo

    def validate_promo(self, code: str, order_amount: float) -> Optional[PromoCode]:
        promo = self._promo_codes.get(code.upper())
        if promo is None:
            return None
        if not promo.is_valid(order_amount):
            return None
        return promo

    def apply_promo(self, code: str, order_amount: float) -> tuple[float, float]:
        """Returns (discount_amount, final_amount)."""
        promo = self.validate_promo(code, order_amount)
        if promo is None:
            return 0.0, order_amount
        discount_pct = promo.apply()
        discount_amount = order_amount * (discount_pct / 100)
        return discount_amount, order_amount - discount_amount

    def calculate_loyalty_discount(self, customer: Customer) -> float:
        tier = customer.loyalty_tier()
        discounts = {
            "gold": 10.0,
            "silver": 5.0,
            "bronze": 2.0,
            "standard": 0.0,
        }
        return discounts[tier]

    def calculate_bulk_discount(self, arrangement: FlowerArrangement) -> float:
        if arrangement.total_stems() >= self._bulk_threshold:
            return self._bulk_discount_pct
        return 0.0

    def calculate_vip_discount(self, customer: Customer) -> float:
        if customer.vip:
            return self._vip_discount_pct
        return 0.0

    def best_discount(self, customer: Customer, arrangement: FlowerArrangement) -> float:
        discounts = [
            self.calculate_loyalty_discount(customer),
            self.calculate_bulk_discount(arrangement),
            self.calculate_vip_discount(customer),
        ]
        return max(discounts)

    def calculate_final_price(
        self,
        arrangement: FlowerArrangement,
        customer: Customer,
        speed: DeliverySpeed,
        promo_code: Optional[str] = None,
    ) -> dict[str, float]:
        subtotal = arrangement.base_price()

        best_disc = self.best_discount(customer, arrangement)
        discount_amount = subtotal * (best_disc / 100)

        promo_discount = 0.0
        if promo_code:
            promo_discount, _ = self.apply_promo(promo_code, subtotal - discount_amount)

        from city_petals.models.order import DELIVERY_FEES

        delivery_fee = DELIVERY_FEES[speed]

        final = subtotal - discount_amount - promo_discount + delivery_fee

        return {
            "subtotal": subtotal,
            "discount_pct": best_disc,
            "discount_amount": discount_amount,
            "promo_discount": promo_discount,
            "delivery_fee": delivery_fee,
            "total": final,
        }

    def set_bulk_threshold(self, threshold: int) -> None:
        if threshold <= 0:
            raise ValueError("Threshold must be positive")
        self._bulk_threshold = threshold

    def set_bulk_discount(self, pct: float) -> None:
        if pct < 0 or pct > 100:
            raise ValueError("Discount must be between 0 and 100")
        self._bulk_discount_pct = pct

    def seasonal_price_adjustment(self, base_price: float, in_season: bool) -> float:
        if not in_season:
            return base_price * (1 + self._seasonal_markup_pct / 100)
        return base_price
