"""Tests for flower models."""

import pytest

from city_petals.models.flower import (
    Flower,
    FlowerArrangement,
    FlowerColor,
    FlowerType,
)


@pytest.fixture
def rose() -> Flower:
    return Flower(
        name="Red Rose",
        flower_type=FlowerType.ROSE,
        color=FlowerColor.RED,
        price_per_stem=3.50,
    )


@pytest.fixture
def lily() -> Flower:
    return Flower(
        name="White Lily",
        flower_type=FlowerType.LILY,
        color=FlowerColor.WHITE,
        price_per_stem=4.00,
    )


class TestFlower:
    def test_discounted_price(self, rose: Flower) -> None:
        assert rose.discounted_price(10) == pytest.approx(3.15)

    def test_discounted_price_zero(self, rose: Flower) -> None:
        assert rose.discounted_price(0) == 3.50

    def test_discounted_price_invalid(self, rose: Flower) -> None:
        with pytest.raises(ValueError):
            rose.discounted_price(-5)
        with pytest.raises(ValueError):
            rose.discounted_price(101)

    def test_is_premium_orchid(self) -> None:
        orchid = Flower(
            name="Orchid",
            flower_type=FlowerType.ORCHID,
            color=FlowerColor.PURPLE,
            price_per_stem=8.0,
        )
        assert orchid.is_premium() is True

    def test_is_premium_rose(self, rose: Flower) -> None:
        assert rose.is_premium() is False


class TestFlowerArrangement:
    def test_add_flower(self, rose: Flower) -> None:
        arr = FlowerArrangement(name="Bouquet")
        arr.add_flower(rose, 5)
        assert arr.total_stems() == 5

    def test_add_flower_invalid_quantity(self, rose: Flower) -> None:
        arr = FlowerArrangement(name="Bouquet")
        with pytest.raises(ValueError):
            arr.add_flower(rose, 0)

    def test_base_price(self, rose: Flower, lily: Flower) -> None:
        arr = FlowerArrangement(name="Mixed")
        arr.add_flower(rose, 10)
        arr.add_flower(lily, 5)
        assert arr.base_price() == pytest.approx(55.0)

    def test_base_price_with_vase(self, rose: Flower) -> None:
        arr = FlowerArrangement(name="Vase Bouquet", vase_included=True)
        arr.add_flower(rose, 10)
        assert arr.base_price() == pytest.approx(50.0)
