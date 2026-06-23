"""Tests for validator utilities."""


from city_petals.utils.validators import (
    validate_customer_name,
    validate_discount,
    validate_email,
    validate_order_id,
    validate_phone,
    validate_price,
    validate_promo_code,
    validate_quantity,
    validate_zip_code,
)


class TestValidateEmail:
    def test_valid_email(self) -> None:
        assert validate_email("user@example.com") is True

    def test_valid_email_with_dots(self) -> None:
        assert validate_email("first.last@domain.org") is True

    def test_valid_email_with_plus(self) -> None:
        assert validate_email("user+tag@example.co") is True

    def test_invalid_no_at(self) -> None:
        assert validate_email("userexample.com") is False

    def test_invalid_no_domain(self) -> None:
        assert validate_email("user@") is False

    def test_invalid_empty(self) -> None:
        assert validate_email("") is False

    def test_invalid_none(self) -> None:
        assert validate_email(None) is False  # type: ignore[arg-type]

    def test_invalid_spaces(self) -> None:
        assert validate_email("user @example.com") is False


class TestValidatePhone:
    def test_valid_10_digits(self) -> None:
        assert validate_phone("5551234567") is True

    def test_valid_formatted(self) -> None:
        assert validate_phone("(555) 123-4567") is True

    def test_valid_dashes(self) -> None:
        assert validate_phone("555-123-4567") is True

    def test_invalid_too_short(self) -> None:
        assert validate_phone("555123") is False

    def test_invalid_too_long(self) -> None:
        assert validate_phone("15551234567") is False

    def test_invalid_empty(self) -> None:
        assert validate_phone("") is False

    def test_invalid_none(self) -> None:
        assert validate_phone(None) is False  # type: ignore[arg-type]


class TestValidateZipCode:
    def test_valid_zip(self) -> None:
        assert validate_zip_code("10001") is True

    def test_valid_zip_leading_zero(self) -> None:
        assert validate_zip_code("01234") is True

    def test_invalid_too_short(self) -> None:
        assert validate_zip_code("1234") is False

    def test_invalid_letters(self) -> None:
        assert validate_zip_code("ABCDE") is False

    def test_invalid_empty(self) -> None:
        assert validate_zip_code("") is False

    def test_invalid_none(self) -> None:
        assert validate_zip_code(None) is False  # type: ignore[arg-type]

    def test_invalid_zip_plus_four(self) -> None:
        assert validate_zip_code("10001-1234") is False


class TestValidateOrderId:
    def test_valid_order_id(self) -> None:
        assert validate_order_id("ORD-20240101-AB12") is True

    def test_invalid_no_prefix(self) -> None:
        assert validate_order_id("20240101-AB12") is False

    def test_invalid_wrong_format(self) -> None:
        assert validate_order_id("ORD-123-AB") is False

    def test_invalid_empty(self) -> None:
        assert validate_order_id("") is False

    def test_invalid_none(self) -> None:
        assert validate_order_id(None) is False  # type: ignore[arg-type]

    def test_invalid_lowercase_suffix(self) -> None:
        assert validate_order_id("ORD-20240101-ab12") is False


class TestValidatePromoCode:
    def test_valid_short(self) -> None:
        assert validate_promo_code("SAVE") is True

    def test_valid_long(self) -> None:
        assert validate_promo_code("SUMMER2024") is True

    def test_valid_numeric(self) -> None:
        assert validate_promo_code("1234") is True

    def test_invalid_too_short(self) -> None:
        assert validate_promo_code("AB") is False

    def test_invalid_special_chars(self) -> None:
        assert validate_promo_code("SAVE-10") is False

    def test_invalid_empty(self) -> None:
        assert validate_promo_code("") is False

    def test_invalid_none(self) -> None:
        assert validate_promo_code(None) is False  # type: ignore[arg-type]


class TestValidateQuantity:
    def test_valid(self) -> None:
        assert validate_quantity(1) is True

    def test_valid_max(self) -> None:
        assert validate_quantity(999) is True

    def test_invalid_zero(self) -> None:
        assert validate_quantity(0) is False

    def test_invalid_negative(self) -> None:
        assert validate_quantity(-1) is False

    def test_invalid_too_large(self) -> None:
        assert validate_quantity(1000) is False

    def test_invalid_float(self) -> None:
        assert validate_quantity(1.5) is False  # type: ignore[arg-type]


class TestValidatePrice:
    def test_valid_zero(self) -> None:
        assert validate_price(0) is True

    def test_valid_positive(self) -> None:
        assert validate_price(49.99) is True

    def test_invalid_negative(self) -> None:
        assert validate_price(-1.0) is False

    def test_valid_int(self) -> None:
        assert validate_price(10) is True


class TestValidateDiscount:
    def test_valid_zero(self) -> None:
        assert validate_discount(0) is True

    def test_valid_100(self) -> None:
        assert validate_discount(100) is True

    def test_valid_middle(self) -> None:
        assert validate_discount(25.5) is True

    def test_invalid_negative(self) -> None:
        assert validate_discount(-1) is False

    def test_invalid_over_100(self) -> None:
        assert validate_discount(101) is False


class TestValidateCustomerName:
    def test_valid_simple(self) -> None:
        assert validate_customer_name("Jane Doe") is True

    def test_valid_hyphenated(self) -> None:
        assert validate_customer_name("Mary-Jane O'Brien") is True

    def test_invalid_too_short(self) -> None:
        assert validate_customer_name("A") is False

    def test_invalid_empty(self) -> None:
        assert validate_customer_name("") is False

    def test_invalid_numbers(self) -> None:
        assert validate_customer_name("Jane123") is False

    def test_invalid_none(self) -> None:
        assert validate_customer_name(None) is False  # type: ignore[arg-type]

    def test_invalid_too_long(self) -> None:
        assert validate_customer_name("A" * 101) is False
