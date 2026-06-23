"""Input validation utilities."""

from __future__ import annotations

import re


def validate_email(email: str) -> bool:
    if not email or not isinstance(email, str):
        return False
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    if not phone or not isinstance(phone, str):
        return False
    digits = re.sub(r"[^\d]", "", phone)
    return len(digits) == 10


def validate_zip_code(zip_code: str) -> bool:
    if not zip_code or not isinstance(zip_code, str):
        return False
    return bool(re.match(r"^\d{5}$", zip_code))


def validate_order_id(order_id: str) -> bool:
    if not order_id or not isinstance(order_id, str):
        return False
    pattern = r"^ORD-\d{8}-[A-Z0-9]{4}$"
    return bool(re.match(pattern, order_id))


def validate_promo_code(code: str) -> bool:
    if not code or not isinstance(code, str):
        return False
    pattern = r"^[A-Z0-9]{4,12}$"
    return bool(re.match(pattern, code.upper()))


def validate_quantity(quantity: int) -> bool:
    return isinstance(quantity, int) and 0 < quantity <= 999


def validate_price(price: float) -> bool:
    return isinstance(price, (int, float)) and price >= 0


def validate_discount(discount: float) -> bool:
    return isinstance(discount, (int, float)) and 0 <= discount <= 100


def validate_customer_name(name: str) -> bool:
    if not name or not isinstance(name, str):
        return False
    stripped = name.strip()
    if len(stripped) < 2 or len(stripped) > 100:
        return False
    return bool(re.match(r"^[a-zA-Z\s\-'.]+$", stripped))
