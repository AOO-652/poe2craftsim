from poe2_pipeline import MVP_ITEM_SLOTS, REPOE_POE2_REPO


def test_mvp_item_slots() -> None:
    assert REPOE_POE2_REPO == "repoe-fork/poe2"
    assert list(MVP_ITEM_SLOTS.keys()) == [
        "boots",
        "rings",
        "amulets",
        "body_armour",
        "bows",
    ]
