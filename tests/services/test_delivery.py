"""Tests for delivery service."""

from datetime import date, time, timedelta

import pytest

from city_petals.models.customer import Address
from city_petals.models.flower import (
    Flower,
    FlowerArrangement,
    FlowerColor,
    FlowerType,
)
from city_petals.models.order import DeliverySpeed, Order, OrderStatus
from city_petals.services.delivery import (
    DeliveryService,
    DeliverySlot,
    DeliveryZone,
)


@pytest.fixture
def downtown_address() -> Address:
    return Address(street="1 Wall St", city="NYC", state="NY", zip_code="10001")


@pytest.fixture
def suburbs_address() -> Address:
    return Address(street="5 Elm", city="Burb", state="NY", zip_code="10301")


@pytest.fixture
def unknown_address() -> Address:
    return Address(street="999 Far", city="Far", state="NY", zip_code="99999")


@pytest.fixture
def service() -> DeliveryService:
    return DeliveryService()


@pytest.fixture
def sample_slot() -> DeliverySlot:
    return DeliverySlot(
        slot_date=date(2024, 7, 1),
        start_time=time(9, 0),
        end_time=time(12, 0),
        max_deliveries=3,
    )


@pytest.fixture
def sample_order(downtown_address: Address) -> Order:
    arr = FlowerArrangement(name="Test")
    rose = Flower("Rose", FlowerType.ROSE, FlowerColor.RED, 3.0)
    arr.add_flower(rose, 5)
    order = Order(
        order_id="ORD-001",
        customer_id="C1",
        arrangement=arr,
        delivery_address=downtown_address,
    )
    order.confirm()
    return order


class TestDeliverySlot:
    def test_is_available(self, sample_slot: DeliverySlot) -> None:
        assert sample_slot.is_available() is True

    def test_is_available_full(self, sample_slot: DeliverySlot) -> None:
        sample_slot.current_deliveries = 3
        assert sample_slot.is_available() is False

    def test_book(self, sample_slot: DeliverySlot) -> None:
        assert sample_slot.book() is True
        assert sample_slot.current_deliveries == 1

    def test_book_when_full(self, sample_slot: DeliverySlot) -> None:
        sample_slot.current_deliveries = 3
        assert sample_slot.book() is False

    def test_availability_pct(self, sample_slot: DeliverySlot) -> None:
        sample_slot.current_deliveries = 1
        assert sample_slot.availability_pct() == pytest.approx(66.67, rel=0.01)

    def test_availability_pct_zero_max(self) -> None:
        slot = DeliverySlot(
            slot_date=date(2024, 7, 1),
            start_time=time(9, 0),
            end_time=time(12, 0),
            max_deliveries=0,
        )
        assert slot.availability_pct() == 0.0

    def test_label(self, sample_slot: DeliverySlot) -> None:
        label = sample_slot.label()
        assert "2024-07-01" in label
        assert "09:00" in label
        assert "12:00" in label


class TestDeliveryService:
    def test_add_slot_and_get_available(
        self, service: DeliveryService, sample_slot: DeliverySlot
    ) -> None:
        service.add_slot(sample_slot)
        slots = service.get_available_slots(date(2024, 7, 1))
        assert len(slots) == 1

    def test_get_available_slots_empty(self, service: DeliveryService) -> None:
        slots = service.get_available_slots(date(2024, 7, 1))
        assert slots == []

    def test_get_available_slots_excludes_full(
        self, service: DeliveryService, sample_slot: DeliverySlot
    ) -> None:
        sample_slot.current_deliveries = 3
        service.add_slot(sample_slot)
        slots = service.get_available_slots(date(2024, 7, 1))
        assert slots == []

    def test_determine_zone_downtown(
        self, service: DeliveryService, downtown_address: Address
    ) -> None:
        zone = service.determine_zone(downtown_address)
        assert zone == DeliveryZone.DOWNTOWN

    def test_determine_zone_suburbs(
        self, service: DeliveryService, suburbs_address: Address
    ) -> None:
        zone = service.determine_zone(suburbs_address)
        assert zone == DeliveryZone.SUBURBS

    def test_determine_zone_unknown(
        self, service: DeliveryService, unknown_address: Address
    ) -> None:
        zone = service.determine_zone(unknown_address)
        assert zone is None

    def test_zone_surcharge(self, service: DeliveryService) -> None:
        assert service.zone_surcharge(DeliveryZone.DOWNTOWN) == 0.0
        assert service.zone_surcharge(DeliveryZone.SUBURBS) == 5.0
        assert service.zone_surcharge(DeliveryZone.OUTER) == 8.0

    def test_calculate_delivery_cost(
        self, service: DeliveryService, downtown_address: Address
    ) -> None:
        cost = service.calculate_delivery_cost(
            downtown_address, DeliverySpeed.STANDARD
        )
        assert cost == pytest.approx(5.99)  # base fee, no surcharge

    def test_calculate_delivery_cost_suburbs(
        self, service: DeliveryService, suburbs_address: Address
    ) -> None:
        cost = service.calculate_delivery_cost(
            suburbs_address, DeliverySpeed.EXPRESS
        )
        assert cost == pytest.approx(12.99 + 5.0)

    def test_calculate_delivery_cost_unknown_zone(
        self, service: DeliveryService, unknown_address: Address
    ) -> None:
        cost = service.calculate_delivery_cost(
            unknown_address, DeliverySpeed.STANDARD
        )
        assert cost is None

    def test_schedule_delivery(
        self, service: DeliveryService, sample_order: Order, sample_slot: DeliverySlot
    ) -> None:
        service.add_slot(sample_slot)
        result = service.schedule_delivery(sample_order, sample_slot)
        assert result is True
        assert sample_order.scheduled_delivery == sample_slot.slot_date

    def test_schedule_delivery_slot_full(
        self, service: DeliveryService, sample_order: Order, sample_slot: DeliverySlot
    ) -> None:
        sample_slot.current_deliveries = 3
        result = service.schedule_delivery(sample_order, sample_slot)
        assert result is False

    def test_schedule_delivery_cancelled_order(
        self, service: DeliveryService, sample_slot: DeliverySlot, downtown_address: Address
    ) -> None:
        arr = FlowerArrangement(name="X")
        arr.add_flower(Flower("R", FlowerType.ROSE, FlowerColor.RED, 1.0), 1)
        order = Order(
            order_id="ORD-C",
            customer_id="C1",
            arrangement=arr,
            delivery_address=downtown_address,
            status=OrderStatus.CANCELLED,
        )
        result = service.schedule_delivery(order, sample_slot)
        assert result is False

    def test_complete_delivery(
        self, service: DeliveryService, sample_order: Order, sample_slot: DeliverySlot
    ) -> None:
        service.schedule_delivery(sample_order, sample_slot)
        result = service.complete_delivery("ORD-001")
        assert result is True
        assert sample_order.status == OrderStatus.DELIVERED

    def test_complete_delivery_not_found(self, service: DeliveryService) -> None:
        assert service.complete_delivery("NONEXISTENT") is False

    def test_get_active_deliveries(
        self, service: DeliveryService, sample_order: Order, sample_slot: DeliverySlot
    ) -> None:
        service.schedule_delivery(sample_order, sample_slot)
        actives = service.get_active_deliveries()
        assert len(actives) == 1
        assert actives[0].order_id == "ORD-001"

    def test_can_deliver_same_day_downtown(
        self, service: DeliveryService, downtown_address: Address
    ) -> None:
        assert service.can_deliver_same_day(downtown_address) is True

    def test_can_deliver_same_day_suburbs(
        self, service: DeliveryService, suburbs_address: Address
    ) -> None:
        assert service.can_deliver_same_day(suburbs_address) is False

    def test_can_deliver_same_day_unknown(
        self, service: DeliveryService, unknown_address: Address
    ) -> None:
        assert service.can_deliver_same_day(unknown_address) is False

    def test_estimated_delivery_window(self, service: DeliveryService) -> None:
        window = service.estimated_delivery_window(
            DeliveryZone.DOWNTOWN, DeliverySpeed.SAME_DAY
        )
        assert window == timedelta(hours=2)

    def test_estimated_delivery_window_suburbs_standard(
        self, service: DeliveryService
    ) -> None:
        window = service.estimated_delivery_window(
            DeliveryZone.SUBURBS, DeliverySpeed.STANDARD
        )
        assert window == timedelta(hours=16)

    def test_daily_capacity(
        self, service: DeliveryService, sample_slot: DeliverySlot
    ) -> None:
        service.add_slot(sample_slot)
        cap = service.daily_capacity(date(2024, 7, 1))
        assert cap == 3

    def test_daily_capacity_partial(
        self, service: DeliveryService, sample_slot: DeliverySlot
    ) -> None:
        sample_slot.current_deliveries = 1
        service.add_slot(sample_slot)
        cap = service.daily_capacity(date(2024, 7, 1))
        assert cap == 2

    def test_daily_capacity_no_slots(self, service: DeliveryService) -> None:
        cap = service.daily_capacity(date(2024, 7, 1))
        assert cap == 0
