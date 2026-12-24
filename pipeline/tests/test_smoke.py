from poe2_pipeline import CATEGORY_ORDER, CRAFTABLE_ITEM_CLASSES, REPOE_POE2_REPO


def test_all_craftable_classes_registered() -> None:
    assert REPOE_POE2_REPO == "repoe-fork/poe2"
    assert len(CRAFTABLE_ITEM_CLASSES) == 38
    slugs = [c.slug for c in CRAFTABLE_ITEM_CLASSES]
    assert len(slugs) == len(set(slugs))
    for cls in CRAFTABLE_ITEM_CLASSES:
        assert cls.category in CATEGORY_ORDER
