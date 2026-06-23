"""Output formatting utilities."""

from __future__ import annotations

from datetime import date, datetime


def format_currency(amount: float, symbol: str = "$") -> str:
    if amount < 0:
        return f"-{symbol}{abs(amount):,.2f}"
    return f"{symbol}{amount:,.2f}"


def format_phone(phone: str) -> str:
    import re

    digits = re.sub(r"[^\d]", "", phone)
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    return phone


def format_date_range(start: date, end: date) -> str:
    if start == end:
        return start.strftime("%B %d, %Y")
    if start.year == end.year:
        if start.month == end.month:
            return f"{start.strftime('%B %d')} - {end.strftime('%d, %Y')}"
        return f"{start.strftime('%B %d')} - {end.strftime('%B %d, %Y')}"
    return f"{start.strftime('%B %d, %Y')} - {end.strftime('%B %d, %Y')}"


def format_order_id(order_id: str) -> str:
    return order_id.upper().strip()


def format_customer_name(first: str, last: str) -> str:
    return f"{first.strip().title()} {last.strip().title()}"


def format_delivery_eta(eta: datetime) -> str:
    now = datetime.now()
    diff = eta - now
    if diff.total_seconds() < 0:
        return "Delivered"
    hours = int(diff.total_seconds() // 3600)
    minutes = int((diff.total_seconds() % 3600) // 60)
    if hours > 24:
        days = hours // 24
        return f"{days} day{'s' if days > 1 else ''}"
    if hours > 0:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


def format_arrangement_summary(
    name: str, stems: int, price: float, vase: bool = False
) -> str:
    parts = [f'"{name}"', f"{stems} stems", format_currency(price)]
    if vase:
        parts.append("+ vase")
    return " | ".join(parts)


def format_stock_status(quantity: int, threshold: int) -> str:
    if quantity <= 0:
        return "OUT OF STOCK"
    if quantity <= threshold:
        return f"LOW STOCK ({quantity} remaining)"
    return f"In Stock ({quantity})"


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix
