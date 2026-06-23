"""Tests for customer model."""

import pytest

from city_petals.models.customer import Address, Customer


@pytest.fixture
def address() -> Address:
    return Address(
        street="123 Main St",
        city="New York",
        state="NY",
        zip_code="10001",
    )


@pytest.fixture
def customer(address: Address) -> Customer:
    return Customer(
        customer_id="C001",
        name="Jane Doe",
        email="jane@example.com",
        phone="5551234567",
        address=address,
    )


class TestAddress:
    def test_full_address(self, address: Address) -> None:
        assert address.full_address() == "123 Main St, New York, NY 10001"

    def test_full_address_with_apt(self) -> None:
        addr = Address(
            street="456 Oak Ave",
            city="Brooklyn",
            state="NY",
            zip_code="11201",
            apartment="4B",
        )
        assert "Apt 4B" in addr.full_address()

    def test_is_valid(self, address: Address) -> None:
        assert address.is_valid() is True

    def test_is_valid_bad_zip(self) -> None:
        addr = Address(street="x", city="y", state="z", zip_code="abc")
        assert addr.is_valid() is False


class TestCustomer:
    def test_add_loyalty_points(self, customer: Customer) -> None:
        customer.add_loyalty_points(100)
        assert customer.loyalty_points == 100

    def test_add_negative_points_raises(self, customer: Customer) -> None:
        with pytest.raises(ValueError):
            customer.add_loyalty_points(-10)

    def test_loyalty_tier_standard(self, customer: Customer) -> None:
        assert customer.loyalty_tier() == "standard"

    def test_loyalty_tier_gold(self, customer: Customer) -> None:
        customer.loyalty_points = 1000
        assert customer.loyalty_tier() == "gold"
