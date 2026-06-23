"""Tests for formatter utilities."""

from datetime import date, datetime, timedelta

from city_petals.utils.formatters import (
    format_arrangement_summary,
    format_currency,
    format_customer_name,
    format_date_range,
    format_delivery_eta,
    format_order_id,
    format_phone,
    format_stock_status,
    truncate_text,
)


class TestFormatCurrency:
    def test_positive(self) -> None:
        assert format_currency(19.99) == "$19.99"

    def test_zero(self) -> None:
        assert format_currency(0) == "$0.00"

    def test_negative(self) -> None:
        assert format_currency(-5.50) == "-$5.50"

    def test_large_number(self) -> None:
        assert format_currency(1234567.89) == "$1,234,567.89"

    def test_custom_symbol(self) -> None:
        assert format_currency(10.00, symbol="EUR ") == "EUR 10.00"


class TestFormatPhone:
    def test_10_digits(self) -> None:
        assert format_phone("5551234567") == "(555) 123-4567"

    def test_already_formatted(self) -> None:
        assert format_phone("(555) 123-4567") == "(555) 123-4567"

    def test_with_dashes(self) -> None:
        assert format_phone("555-123-4567") == "(555) 123-4567"

    def test_wrong_length_returned_as_is(self) -> None:
        assert format_phone("123") == "123"

    def test_international_returned_as_is(self) -> None:
        assert format_phone("+15551234567") == "+15551234567"


class TestFormatDateRange:
    def test_same_day(self) -> None:
        d = date(2024, 6, 15)
        assert format_date_range(d, d) == "June 15, 2024"

    def test_same_month(self) -> None:
        start = date(2024, 6, 10)
        end = date(2024, 6, 20)
        assert format_date_range(start, end) == "June 10 - 20, 2024"

    def test_same_year_different_month(self) -> None:
        start = date(2024, 3, 1)
        end = date(2024, 6, 30)
        assert format_date_range(start, end) == "March 01 - June 30, 2024"

    def test_different_year(self) -> None:
        start = date(2023, 12, 25)
        end = date(2024, 1, 5)
        result = format_date_range(start, end)
        assert "2023" in result
        assert "2024" in result


class TestFormatOrderId:
    def test_uppercase(self) -> None:
        assert format_order_id("ord-123") == "ORD-123"

    def test_strips_whitespace(self) -> None:
        assert format_order_id("  ORD-456  ") == "ORD-456"


class TestFormatCustomerName:
    def test_simple(self) -> None:
        assert format_customer_name("jane", "doe") == "Jane Doe"

    def test_extra_spaces(self) -> None:
        assert format_customer_name("  john  ", "  smith  ") == "John Smith"

    def test_mixed_case(self) -> None:
        assert format_customer_name("ALICE", "WONDER") == "Alice Wonder"


class TestFormatDeliveryEta:
    def test_delivered(self) -> None:
        past = datetime.now() - timedelta(hours=1)
        assert format_delivery_eta(past) == "Delivered"

    def test_minutes(self) -> None:
        eta = datetime.now() + timedelta(minutes=30)
        result = format_delivery_eta(eta)
        assert "m" in result
        assert "h" not in result

    def test_hours(self) -> None:
        eta = datetime.now() + timedelta(hours=5, minutes=20)
        result = format_delivery_eta(eta)
        assert "h" in result
        assert "m" in result

    def test_days(self) -> None:
        eta = datetime.now() + timedelta(days=3)
        result = format_delivery_eta(eta)
        assert "day" in result


class TestFormatArrangementSummary:
    def test_basic(self) -> None:
        result = format_arrangement_summary("Spring Mix", 12, 45.00)
        assert '"Spring Mix"' in result
        assert "12 stems" in result
        assert "$45.00" in result

    def test_with_vase(self) -> None:
        result = format_arrangement_summary("Roses", 6, 30.00, vase=True)
        assert "+ vase" in result

    def test_without_vase(self) -> None:
        result = format_arrangement_summary("Tulips", 10, 25.00, vase=False)
        assert "vase" not in result


class TestFormatStockStatus:
    def test_out_of_stock(self) -> None:
        assert format_stock_status(0, 10) == "OUT OF STOCK"

    def test_low_stock(self) -> None:
        result = format_stock_status(5, 10)
        assert "LOW STOCK" in result
        assert "5" in result

    def test_in_stock(self) -> None:
        result = format_stock_status(50, 10)
        assert "In Stock" in result
        assert "50" in result


class TestTruncateText:
    def test_short_text(self) -> None:
        assert truncate_text("Hello", max_length=50) == "Hello"

    def test_exact_length(self) -> None:
        text = "A" * 50
        assert truncate_text(text, max_length=50) == text

    def test_truncated(self) -> None:
        text = "A" * 100
        result = truncate_text(text, max_length=50)
        assert len(result) == 50
        assert result.endswith("...")

    def test_custom_suffix(self) -> None:
        text = "A" * 100
        result = truncate_text(text, max_length=20, suffix="~")
        assert result.endswith("~")
        assert len(result) == 20
