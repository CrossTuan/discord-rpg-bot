"""
Test item catalog system: weapons, cores, runes, potions, foods, materials, armors
"""

from item_catalog import (
    ItemCategory, get_item_price, calculate_rune_sell_price,
    calculate_armor_sell_price, get_armor_set_bonus
)
from runes import RuneType
from equipment import Rarity


def test_weapon_prices():
    print("=" * 60)
    print("WEAPON PRICES")
    print("=" * 60)
    
    # Training sword - special case
    price = get_item_price(ItemCategory.WEAPON, "training_sword")
    print(f"Training Sword: sell {price.sell_gold}G (expected 100G)")
    assert price.sell_gold == 100
    
    # Other weapons
    price = get_item_price(ItemCategory.WEAPON, "longsword")
    print(f"Longsword: sell {price.sell_gold}G (expected 10000G)")
    assert price.sell_gold == 10000
    
    print("✓ Weapon prices OK\n")


def test_core_prices():
    print("=" * 60)
    print("CORE PRICES")
    print("=" * 60)
    
    for core_name in ["ruined_core", "martial_core", "arcane_core"]:
        price = get_item_price(ItemCategory.CORE, core_name)
        print(f"{core_name}: sell {price.sell_gold}G")
        assert price.sell_gold == 10000
    
    print("✓ Core prices OK\n")


def test_rune_prices():
    print("=" * 60)
    print("RUNE PRICES")
    print("=" * 60)
    
    # Level 0 rune
    price = get_item_price(ItemCategory.RUNE, "vitality", level=0, rune_type=RuneType.VITALITY)
    print(f"Vitality lv0: sell {price.sell_magic_stone} MS (expected 40)")
    assert price.sell_magic_stone == 40
    
    # Level 7 rune: 50 + (10+20+40+80+160+320+640) = 1320 * 0.8 = 1056
    expected = int((50 + 10 + 20 + 40 + 80 + 160 + 320 + 640) * 0.8)
    price = get_item_price(ItemCategory.RUNE, "vitality", level=7, rune_type=RuneType.VITALITY)
    print(f"Vitality lv7: sell {price.sell_magic_stone} MS (expected {expected})")
    assert price.sell_magic_stone == expected
    
    print("✓ Rune prices OK\n")


def test_potion_prices():
    print("=" * 60)
    print("POTION PRICES")
    print("=" * 60)
    
    potions = [
        ("minor_healing_potion", 200, 100),
        ("healing_potion", 3000, 1500),
        ("potion_of_experience", 10000, 5000),
    ]
    
    for name, buy, sell in potions:
        price = get_item_price(ItemCategory.POTION, name)
        print(f"{name}: buy {price.buy_gold}G, sell {price.sell_gold}G")
        assert price.buy_gold == buy
        assert price.sell_gold == sell
    
    print("✓ Potion prices OK\n")


def test_food_prices():
    print("=" * 60)
    print("FOOD PRICES")
    print("=" * 60)
    
    # Recipe
    price = get_item_price(ItemCategory.FOOD, "roasted_meat_recipe")
    print(f"Roasted Meat Recipe: buy {price.buy_gold}G, sell {price.sell_gold}G")
    assert price.buy_gold == 60000
    assert price.sell_gold == 1000
    
    # Food
    price = get_item_price(ItemCategory.FOOD, "roasted_meat")
    print(f"Roasted Meat: buy {price.buy_gold}G, sell {price.sell_gold}G")
    assert price.buy_gold == 3000
    assert price.sell_gold == 1500
    
    print("✓ Food prices OK\n")


def test_material_prices():
    print("=" * 60)
    print("MATERIAL PRICES")
    print("=" * 60)
    
    # Herbs - 2G
    price = get_item_price(ItemCategory.MATERIAL, "nettle")
    print(f"Nettle (herb): sell {price.sell_gold}G (expected 2)")
    assert price.sell_gold == 2
    
    # Meat - 10G
    price = get_item_price(ItemCategory.MATERIAL, "monster_meat")
    print(f"Monster Meat: sell {price.sell_gold}G (expected 10)")
    assert price.sell_gold == 10
    
    # Leather - varies
    price = get_item_price(ItemCategory.MATERIAL, "medium_monster_leather")
    print(f"Medium Monster Leather: sell {price.sell_gold}G (expected 200)")
    assert price.sell_gold == 200
    
    print("✓ Material prices OK\n")


def test_ore_wood_prices():
    print("=" * 60)
    print("ORE & WOOD PRICES")
    print("=" * 60)
    
    # Ores
    price = get_item_price(ItemCategory.ORE, "iron_ore")
    print(f"Iron Ore: sell {price.sell_gold}G (expected 5)")
    assert price.sell_gold == 5
    
    price = get_item_price(ItemCategory.ORE, "mithril_bar")
    print(f"Mithril Bar: sell {price.sell_gold}G (expected 100)")
    assert price.sell_gold == 100
    
    # Woods
    price = get_item_price(ItemCategory.WOOD, "raw_darkwood")
    print(f"Raw Darkwood: sell {price.sell_gold}G (expected 8)")
    assert price.sell_gold == 8
    
    price = get_item_price(ItemCategory.WOOD, "bloodwood")
    print(f"Bloodwood: sell {price.sell_gold}G (expected 15)")
    assert price.sell_gold == 15
    
    print("✓ Ore & Wood prices OK\n")


def test_armor_prices():
    print("=" * 60)
    print("ARMOR PRICES")
    print("=" * 60)
    
    # Common lv5
    price = calculate_armor_sell_price(Rarity.COMMON, 5)
    print(f"Common lv5 armor: {price} MS (expected 1)")
    assert price == 1
    
    # Rare lv25
    price = calculate_armor_sell_price(Rarity.RARE, 25)
    print(f"Rare lv25 armor: {price} MS (expected 9)")
    assert price == 9
    
    # Unique lv45
    price = calculate_armor_sell_price(Rarity.UNIQUE, 45)
    print(f"Unique lv45 armor: {price} MS (expected 50)")
    assert price == 50
    
    print("✓ Armor prices OK\n")


def test_armor_set_bonus():
    print("=" * 60)
    print("ARMOR SET BONUS")
    print("=" * 60)
    
    # 2/4 Knight Set
    equipped = ["knight_helm", "knight_armor"]
    set_name, count, bonus_2, bonus_4 = get_armor_set_bonus(equipped)
    print(f"2/4 {set_name}: {bonus_2}")
    assert set_name == "Knight Set"
    assert count == 2
    assert bonus_2 == "str_percent:0.10"
    assert bonus_4 is None
    
    # 4/4 Knight Set
    equipped = ["knight_helm", "knight_armor", "knight_legguards", "knight_gauntlets"]
    set_name, count, bonus_2, bonus_4 = get_armor_set_bonus(equipped)
    print(f"4/4 {set_name}: {bonus_2} + {bonus_4}")
    assert count == 4
    assert bonus_2 == "str_percent:0.10"
    assert bonus_4 == "hp_regen:0.04"
    
    # Mixed pieces (no set)
    equipped = ["knight_helm", "iron_armor", "leather_pants"]
    set_name, count, bonus_2, bonus_4 = get_armor_set_bonus(equipped)
    print(f"Mixed: {set_name} (expected None)")
    assert set_name is None
    
    print("✓ Armor set bonus OK\n")


if __name__ == "__main__":
    test_weapon_prices()
    test_core_prices()
    test_rune_prices()
    test_potion_prices()
    test_food_prices()
    test_material_prices()
    test_ore_wood_prices()
    test_armor_prices()
    test_armor_set_bonus()
    
    print("=" * 60)
    print("ALL TESTS PASSED ✓")
    print("=" * 60)
