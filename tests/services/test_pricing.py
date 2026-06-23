"""Tests for pricing service."""

from datetime import date, timedelta

import pytest

from city_petals.models.customer import Address, Customer
from city_petals.models.flower import (
    Flower,
    FlowerArrangement,
    FlowerColor,
    FlowerType,
)
from city_petals.models.order import DeliverySpeed
from city_petals.services.pricing import PricingService, PromoCode


@pytest.fixture
def address() -> Address:
    return Address(street="1 Main", city="NYC", state="NY", zip_code="10001")


@pytest.fixture
def customer(address: Address) -> Customer:
    return Customer(
        customer_id="C1",
        name="Test User",
        email="t@t.com",
        phone="5550001111",
        address=address,
    )


@pytest.fixture
def rose() -> Flower:
    return Flower(
        name="Rose",
        flower_type=FlowerType.ROSE,
        color=FlowerColor.RED,
        price_per_stem=3.00,
    )


@pytest.fixture
def arrangement(rose: Flower) -> FlowerArrangement:
    arr = FlowerArrangement(name="Test Bouquet")
    arr.add_flower(rose, 10)
    return arr


@pytest.fixture
def service() -> PricingService:
    return PricingService()


class TestPromoCode:
    def test_is_valid(self) -> None:
        promo = PromoCode(code="SAVE10", discount_pct=10.0, min_order_amount=20.0)
        assert promo.is_valid(25.0) is True

    def test_is_valid_below_min(self) -> None:
        promo = PromoCode(code="SAVE10", discount_pct=10.0, min_order_amount=50.0)
        assert promo.is_valid(25.0) is False

    def test_is_valid_max_uses_reached(self) -> None:
        promo = PromoCode(code="LIMIT", discount_pct=5.0, max_uses=1, current_uses=1)
        assert promo.is_valid(100.0) is False

    def test_is_valid_before_start_date(self) -> None:
        future = date.today() + timedelta(days=30)
        promo = PromoCode(code="FUTURE", discount_pct=10.0, valid_from=future)
        assert promo.is_valid(100.0) is False

    def test_is_valid_after_end_date(self) -> None:
        past = date.today() - timedelta(days=1)
        promo = PromoCode(code="EXPIRED", discount_pct=10.0, valid_until=past)
        assert promo.is_valid(100.0) is False

    def test_apply(self) -> None:
        promo = PromoCode(code="SAVE10", discount_pct=10.0)
        result = promo.apply()
        assert result == 10.0
        assert promo.current_uses == 1


class TestPricingService:
    def test_add_and_validate_promo(self, service: PricingService) -> None:
        promo = PromoCode(code="SUMMER", discount_pct=15.0)
        service.add_promo_code(promo)
        result = service.validate_promo("SUMMER", 50.0)
        assert result is not None
        assert result.discount_pct == 15.0

    def test_validate_promo_not_found(self, service: PricingService) -> None:
        assert service.validate_promo("FAKE", 50.0) is None

    def test_validate_promo_invalid(self, service: PricingService) -> None:
        promo = PromoCode(code="MIN50", discount_pct=10.0, min_order_amount=50.0)
        service.add_promo_code(promo)
        assert service.validate_promo("MIN50", 25.0) is None

    def test_apply_promo(self, service: PricingService) -> None:
        promo = PromoCode(code="SAVE20", discount_pct=20.0)
        service.add_promo_code(promo)
        discount, final = service.apply_promo("SAVE20", 100.0)
        assert discount == pytest.approx(20.0)
        assert final == pytest.approx(80.0)

    def test_apply_promo_invalid(self, service: PricingService) -> None:
        discount, final = service.apply_promo("NOPE", 100.0)
        assert discount == 0.0
        assert final == 100.0

    def test_loyalty_discount_gold(
        self, service: PricingService, customer: Customer
    ) -> None:
        customer.loyalty_points = 1000
        assert service.calculate_loyalty_discount(customer) == 10.0

    def test_loyalty_discount_silver(
        self, service: PricingService, customer: Customer
    ) -> None:
        customer.loyalty_points = 500
        assert service.calculate_loyalty_discount(customer) == 5.0

    def test_loyalty_discount_bronze(
        self, service: PricingService, customer: Customer
    ) -> None:
        customer.loyalty_points = 100
        assert service.calculate_loyalty_discount(customer) == 2.0

    def test_loyalty_discount_standard(
        self, service: PricingService, customer: Customer
    ) -> None:
        customer.loyalty_points = 0
        assert service.calculate_loyalty_discount(customer) == 0.0

    def test_bulk_discount_above_threshold(
        self, service: PricingService, rose: Flower
    ) -> None:
        arr = FlowerArrangement(name="Big")
        arr.add_flower(rose, 60)
        assert service.calculate_bulk_discount(arr) == 10.0

    def test_bulk_discount_below_threshold(
        self, service: PricingService, arrangement: FlowerArrangement
    ) -> None:
        assert service.calculate_bulk_discount(arrangement) == 0.0

    def test_vip_discount(
        self, service: PricingService, customer: Customer
    ) -> None:
        customer.vip = True
        assert service.calculate_vip_discount(customer) == 15.0

    def test_vip_discount_non_vip(
        self, service: PricingService, customer: Customer
    ) -> None:
        customer.vip = False
        assert service.calculate_vip_discount(customer) == 0.0

    def test_best_discount_picks_max(
        self, service: PricingService, customer: Customer, arrangement: FlowerArrangement
    ) -> None:
        customer.vip = True
        customer.loyalty_points = 1000
        best = service.best_discount(customer, arrangement)
        assert best == 15.0  # VIP is highest

    def test_calculate_final_price(
        self, service: PricingService, customer: Customer, arrangement: FlowerArrangement
    ) -> None:
        result = service.calculate_final_price(
            arrangement, customer, DeliverySpeed.STANDARD
        )
        assert "subtotal" in result
        assert "total" in result
        assert result["subtotal"] == pytest.approx(30.0)
        assert result["delivery_fee"] == pytest.approx(5.99)

    def test_calculate_final_price_with_promo(
        self, service: PricingService, customer: Customer, arrangement: FlowerArrangement
    ) -> None:
        promo = PromoCode(code="EXTRA5", discount_pct=5.0)
        service.add_promo_code(promo)
        result = service.calculate_final_price(
            arrangement, customer, DeliverySpeed.STANDARD, promo_code="EXTRA5"
        )
        assert result["promo_discount"] > 0

    def test_set_bulk_threshold(self, service: PricingService) -> None:
        service.set_bulk_threshold(25)
        # Now 10 stems should not trigger
        arr = FlowerArrangement(name="Small")
        rose = Flower("R", FlowerType.ROSE, FlowerColor.RED, 3.0)
        arr.add_flower(rose, 10)
        assert service.calculate_bulk_discount(arr) == 0.0

    def test_set_bulk_threshold_invalid(self, service: PricingService) -> None:
        with pytest.raises(ValueError):
            service.set_bulk_threshold(0)

    def test_set_bulk_discount(self, service: PricingService) -> None:
        service.set_bulk_discount(20.0)
        arr = FlowerArrangement(name="Big")
        rose = Flower("R", FlowerType.ROSE, FlowerColor.RED, 3.0)
        arr.add_flower(rose, 60)
        assert service.calculate_bulk_discount(arr) == 20.0

    def test_set_bulk_discount_invalid(self, service: PricingService) -> None:
        with pytest.raises(ValueError):
            service.set_bulk_discount(-1)
        with pytest.raises(ValueError):
            service.set_bulk_discount(101)

    def test_seasonal_price_adjustment_in_season(
        self, service: PricingService
    ) -> None:
        assert service.seasonal_price_adjustment(10.0, in_season=True) == 10.0

    def test_seasonal_price_adjustment_out_of_season(
        self, service: PricingService
    ) -> None:
        assert service.seasonal_price_adjustment(10.0, in_season=False) == pytest.approx(12.0)
