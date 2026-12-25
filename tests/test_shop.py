import pytest

from shop import Shop, ShopError


def test_shop_without_server():
    shop = Shop({"A": 5})
    shop.reserve("r1", "A", 2)
    assert shop.state() == {"available": {"A": 3}, "active_ids": ["r1"]}

    shop.cancel("r1")
    with pytest.raises(ShopError, match="not_active"):
        shop.cancel("r1")
    assert shop.state() == {"available": {"A": 5}, "active_ids": []}
