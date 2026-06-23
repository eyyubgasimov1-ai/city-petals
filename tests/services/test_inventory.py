"""Tests for inventory service."""

import pytest

from city_petals.models.flower import Flower, FlowerColor, FlowerType
from city_petals.services.inventory import InventoryService


@pytest.fixture
def rose() -> Flower:
    return Flower(
        name="Red Rose",
        flower_type=FlowerType.ROSE,
        color=FlowerColor.RED,
        price_per_stem=3.50,
    )


@pytest.fixture
def service() -> InventoryService:
    return InventoryService()


class TestInventoryService:
    def test_add_stock(self, service: InventoryService, rose: Flower) -> None:
        service.add_stock(rose, 50)
        entry = service.get_stock("Red Rose")
        assert entry is not None
        assert entry.quantity == 50

    def test_add_stock_invalid(self, service: InventoryService, rose: Flower) -> None:
        with pytest.raises(ValueError):
            service.add_stock(rose, 0)

    def test_remove_stock(self, service: InventoryService, rose: Flower) -> None:
        service.add_stock(rose, 50)
        assert service.remove_stock("Red Rose", 10) is True
        entry = service.get_stock("Red Rose")
        assert entry is not None
        assert entry.quantity == 40

    def test_remove_stock_insufficient(
        self, service: InventoryService, rose: Flower
    ) -> None:
        service.add_stock(rose, 5)
        assert service.remove_stock("Red Rose", 10) is False

    def test_total_items(self, service: InventoryService, rose: Flower) -> None:
        service.add_stock(rose, 100)
        assert service.total_items_in_stock() == 100
