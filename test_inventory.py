from inventory import *
from currencies import CurrencyWallet


def test_inventory_system():
    """Test hệ thống túi đồ"""
    print("=" * 70)
    print("TEST HỆ THỐNG TÚI ĐỒ")
    print("=" * 70)
    
    # Tạo inventory và wallet
    inv = Inventory()
    wallet = CurrencyWallet(gold=500, magic_stone=50)
    inv.currency_wallet = wallet
    
    print("\n✅ Tạo túi đồ mới")
    print(inv.get_summary())
    
    # ===== TEST 1: THÊM VŨ KHÍ =====
    print("\n" + "=" * 70)
    print("TEST 1: THÊM VŨ KHÍ")
    print("=" * 70)
    
    sword = create_weapon_item(
        name="Kiếm sắt",
        weapon_type="Sword",
        rarity="Common",
        level=1,
        attack=25,
        description="Kiếm thép cơ bản"
    )
    
    result = inv.add_item(sword)
    print(f"\n➕ {result['message']}")
    
    bow = create_weapon_item(
        name="Cung gỗ",
        weapon_type="Bow",
        rarity="Uncommon",
        level=3,
        attack=40,
        description="Cung săn bắn"
    )
    
    result = inv.add_item(bow)
    print(f"➕ {result['message']}")
    
    # ===== TEST 2: THÊM CORE =====
    print("\n" + "=" * 70)
    print("TEST 2: THÊM CORE")
    print("=" * 70)
    
    fire_core = create_core_item(
        name="Hỏa Cốt",
        core_type="Fire",
        rarity="Rare",
        level=5,
        bonus_stats={"Strength": 10, "Endurance": 5}
    )
    
    result = inv.add_item(fire_core)
    print(f"\n➕ {result['message']}")
    
    ice_core = create_core_item(
        name="Băng Cốt",
        core_type="Ice",
        rarity="Epic",
        level=7,
        bonus_stats={"Intelligence": 15, "Agility": 8}
    )
    
    result = inv.add_item(ice_core)
    print(f"➕ {result['message']}")
    
    # ===== TEST 3: THÊM RUNES (STACKABLE) =====
    print("\n" + "=" * 70)
    print("TEST 3: THÊM RUNES (STACKABLE)")
    print("=" * 70)
    
    weapon_rune = create_rune_item(
        name="Rune nâng cấp vũ khí",
        rune_type=RuneType.WEAPON_UPGRADE,
        tier=1,
        quantity=10
    )
    
    result = inv.add_item(weapon_rune)
    print(f"\n➕ {result['message']}")
    
    # Thêm thêm runes cùng loại (should stack)
    weapon_rune2 = create_rune_item(
        name="Rune nâng cấp vũ khí",
        rune_type=RuneType.WEAPON_UPGRADE,
        tier=1,
        quantity=5
    )
    
    result = inv.add_item(weapon_rune2)
    print(f"➕ {result['message']}")
    
    core_rune = create_rune_item(
        name="Rune nâng cấp Core",
        rune_type=RuneType.CORE_UPGRADE,
        tier=2,
        quantity=7
    )
    
    result = inv.add_item(core_rune)
    print(f"➕ {result['message']}")
    
    # ===== TEST 4: THÊM GIÁP =====
    print("\n" + "=" * 70)
    print("TEST 4: THÊM GIÁP")
    print("=" * 70)
    
    helmet = create_armor_item(
        name="Mũ sắt",
        armor_type=ArmorType.HELMET,
        rarity="Common",
        level=2,
        defense=15
    )
    
    result = inv.add_item(helmet)
    print(f"\n➕ {result['message']}")
    
    chest = create_armor_item(
        name="Áo giáp thép",
        armor_type=ArmorType.CHEST,
        rarity="Uncommon",
        level=4,
        defense=35
    )
    
    result = inv.add_item(chest)
    print(f"➕ {result['message']}")
    
    gloves = create_armor_item(
        name="Găng tay da",
        armor_type=ArmorType.GLOVES,
        rarity="Common",
        level=1,
        defense=8
    )
    
    result = inv.add_item(gloves)
    print(f"➕ {result['message']}")
    
    boots = create_armor_item(
        name="Ủng sắt",
        armor_type=ArmorType.BOOTS,
        rarity="Rare",
        level=5,
        defense=22
    )
    
    result = inv.add_item(boots)
    print(f"➕ {result['message']}")
    
    # ===== TEST 5: THÊM POTION VÀ MÓN ĂN (STACKABLE) =====
    print("\n" + "=" * 70)
    print("TEST 5: THÊM POTION VÀ MÓN ĂN")
    print("=" * 70)
    
    # Potions
    health_potion = create_potion_item(
        name="Thuốc hồi máu nhỏ",
        potion_type=PotionType.HEALTH,
        effect_value=50,
        duration=0,  # Instant
        cooldown=5,
        quantity=10
    )
    
    result = inv.add_item(health_potion)
    print(f"\n➕ {result['message']}")
    
    mana_potion = create_potion_item(
        name="Thuốc hồi mana",
        potion_type=PotionType.MANA,
        effect_value=100,
        duration=0,
        cooldown=10,
        quantity=5
    )
    
    result = inv.add_item(mana_potion)
    print(f"➕ {result['message']}")
    
    buff_potion = create_potion_item(
        name="Thuốc tăng sức mạnh",
        potion_type=PotionType.BUFF,
        effect_value=20,
        duration=300,  # 5 minutes
        cooldown=0,
        quantity=3
    )
    
    result = inv.add_item(buff_potion)
    print(f"➕ {result['message']}")
    
    # Foods
    steak = create_food_item(
        name="Bít tết bò",
        food_type=FoodType.MEAL,
        health_restore=80,
        mana_restore=0,
        quantity=5
    )
    
    result = inv.add_item(steak)
    print(f"➕ {result['message']}")
    
    sandwich = create_food_item(
        name="Sandwich",
        food_type=FoodType.SNACK,
        health_restore=30,
        mana_restore=20,
        quantity=15
    )
    
    result = inv.add_item(sandwich)
    print(f"➕ {result['message']}")
    
    feast = create_food_item(
        name="Tiệc buffet hoàng gia",
        food_type=FoodType.FEAST,
        health_restore=200,
        mana_restore=100,
        buff_stats={"Strength": 10, "Intelligence": 10},
        buff_duration=600,  # 10 minutes
        quantity=1
    )
    
    result = inv.add_item(feast)
    print(f"➕ {result['message']}")
    
    # ===== TEST 6: THÊM NGUYÊN LIỆU (STACKABLE) =====
    print("\n" + "=" * 70)
    print("TEST 6: THÊM NGUYÊN LIỆU")
    print("=" * 70)
    
    leather = create_material_item(
        name="Da sói",
        material_type=MaterialType.LEATHER,
        grade="Fine",
        source="Monster",
        quantity=25
    )
    
    result = inv.add_item(leather)
    print(f"\n➕ {result['message']}")
    
    meat = create_material_item(
        name="Thịt heo rừng",
        material_type=MaterialType.MEAT,
        grade="Normal",
        source="Monster",
        quantity=15
    )
    
    result = inv.add_item(meat)
    print(f"➕ {result['message']}")
    
    fish = create_material_item(
        name="Cá hồi",
        material_type=MaterialType.FISH,
        grade="Fine",
        source="Fishing",
        quantity=8
    )
    
    result = inv.add_item(fish)
    print(f"➕ {result['message']}")
    
    herb = create_material_item(
        name="Hoa lan rừng",
        material_type=MaterialType.HERB,
        grade="Superior",
        source="Exploration",
        quantity=12
    )
    
    result = inv.add_item(herb)
    print(f"➕ {result['message']}")
    
    # ===== TEST 7: THÊM QUẶNG (STACKABLE) =====
    print("\n" + "=" * 70)
    print("TEST 7: THÊM QUẶNG")
    print("=" * 70)
    
    iron = create_ore_item(
        name="Quặng sắt",
        ore_type="Iron",
        grade="Normal",
        source="Mining",
        quantity=50
    )
    
    result = inv.add_item(iron)
    print(f"\n➕ {result['message']}")
    
    gold_ore = create_ore_item(
        name="Quặng vàng",
        ore_type="Gold",
        grade="Fine",
        source="Chest",
        quantity=20
    )
    
    result = inv.add_item(gold_ore)
    print(f"➕ {result['message']}")
    
    mithril = create_ore_item(
        name="Quặng Mithril",
        ore_type="Mithril",
        grade="Superior",
        source="Mining",
        quantity=5
    )
    
    result = inv.add_item(mithril)
    print(f"➕ {result['message']}")
    
    # ===== TEST 8: THÊM GỖ (STACKABLE) =====
    print("\n" + "=" * 70)
    print("TEST 8: THÊM GỖ")
    print("=" * 70)
    
    oak = create_wood_item(
        name="Gỗ sồi",
        wood_type="Oak",
        grade="Normal",
        source="Logging",
        quantity=40
    )
    
    result = inv.add_item(oak)
    print(f"\n➕ {result['message']}")
    
    pine = create_wood_item(
        name="Gỗ thông",
        wood_type="Pine",
        grade="Fine",
        source="Logging",
        quantity=30
    )
    
    result = inv.add_item(pine)
    print(f"➕ {result['message']}")
    
    elder = create_wood_item(
        name="Gỗ cổ thụ",
        wood_type="Elder",
        grade="Superior",
        source="Chest",
        quantity=8
    )
    
    result = inv.add_item(elder)
    print(f"➕ {result['message']}")
    
    # ===== HIỂN THỊ TÚI ĐỒ ĐẦY ĐỦ =====
    print("\n" + "=" * 70)
    print("HIỂN THỊ TÚI ĐỒ ĐẦY ĐỦ")
    print("=" * 70)
    print(inv.display_inventory())
    
    # ===== TEST 9: XÓA ITEMS =====
    print("\n" + "=" * 70)
    print("TEST 9: XÓA/SỬ DỤNG ITEMS")
    print("=" * 70)
    
    # Dùng 5 rune
    rune_id = list(inv.runes.keys())[0]
    result = inv.remove_item(ItemCategory.RUNE, rune_id, quantity=5)
    print(f"\n➖ {result['message']}")
    
    # Dùng 3 potion hồi máu
    potion_id = list(inv.consumables.keys())[0]
    result = inv.remove_item(ItemCategory.CONSUMABLE, potion_id, quantity=3)
    print(f"➖ {result['message']}")
    
    # Dùng 10 da sói
    leather_id = list(inv.materials.keys())[0]
    result = inv.remove_item(ItemCategory.MATERIAL, leather_id, quantity=10)
    print(f"➖ {result['message']}")
    
    # Dùng 15 quặng sắt
    iron_id = list(inv.ores.keys())[0]
    result = inv.remove_item(ItemCategory.ORE, iron_id, quantity=15)
    print(f"➖ {result['message']}")
    
    # ===== TEST 10: TÌM KIẾM ITEMS =====
    print("\n" + "=" * 70)
    print("TEST 10: TÌM KIẾM ITEMS")
    print("=" * 70)
    
    keyword = "sắt"
    results = inv.search_items(keyword)
    print(f"\n🔍 Tìm kiếm '{keyword}':")
    
    for category, items in results.items():
        print(f"\n{category.value}:")
        for item in items:
            print(f"  • {item}")
    
    # ===== TEST 11: STACKING TEST =====
    print("\n" + "=" * 70)
    print("TEST 11: TEST STACKING")
    print("=" * 70)
    
    # Thêm thêm potion hồi máu (should stack)
    more_health_potion = create_potion_item(
        name="Thuốc hồi máu nhỏ",
        potion_type=PotionType.HEALTH,
        effect_value=50,
        duration=0,
        cooldown=5,
        quantity=5
    )
    
    result = inv.add_item(more_health_potion)
    print(f"\n➕ {result['message']}")
    
    # Thêm thêm sandwich (should stack)
    more_sandwich = create_food_item(
        name="Sandwich",
        food_type=FoodType.SNACK,
        health_restore=30,
        mana_restore=20,
        quantity=10
    )
    
    result = inv.add_item(more_sandwich)
    print(f"➕ {result['message']}")
    
    # Thêm thêm da sói (should stack)
    more_leather = create_material_item(
        name="Da sói",
        material_type=MaterialType.LEATHER,
        grade="Fine",
        source="Monster",
        quantity=20
    )
    
    result = inv.add_item(more_leather)
    print(f"➕ {result['message']}")
    
    # Thêm quặng sắt khác grade (should NOT stack)
    iron_fine = create_ore_item(
        name="Quặng sắt",
        ore_type="Iron",
        grade="Fine",  # Khác grade
        source="Mining",
        quantity=10
    )
    
    result = inv.add_item(iron_fine)
    print(f"➕ {result['message']}")
    
    # ===== TÓM TẮT CUỐI CÙNG =====
    print("\n" + "=" * 70)
    print("TÓM TẮT TÚI ĐỒ")
    print("=" * 70)
    print(inv.get_summary())
    
    # ===== CHỈ HIỂN THỊ MỘT CATEGORY =====
    print("\n" + "=" * 70)
    print("CHỈ HIỂN THỊ: POTION VÀ MÓN ĂN")
    print("=" * 70)
    print(inv.display_inventory(category=ItemCategory.CONSUMABLE))


if __name__ == "__main__":
    test_inventory_system()
