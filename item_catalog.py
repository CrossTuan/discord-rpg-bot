"""
Item catalog system với giá mua/bán cho tất cả loại item
Bao gồm: weapons, cores, runes, potions, foods, ores, woods, materials, armors
"""

from dataclasses import dataclass
from typing import Dict, Optional, Tuple
from enum import Enum

from runes import RuneType, STONE_UPGRADE_COSTS
from equipment import Rarity


class ItemCategory(Enum):
    WEAPON = "weapon"
    CORE = "core"
    RUNE = "rune"
    POTION = "potion"
    FOOD = "food"
    RECIPE = "recipe"
    ORE = "ore"
    WOOD = "wood"
    MATERIAL = "material"
    ARMOR = "armor"
    ACCESSORY = "accessory"


@dataclass
class ItemPrice:
    """Giá mua và bán của item"""
    buy_gold: Optional[int] = None  # None = không thể mua
    sell_gold: Optional[int] = None
    buy_magic_stone: Optional[int] = None
    sell_magic_stone: Optional[int] = None
    
    def can_buy(self) -> bool:
        return self.buy_gold is not None or self.buy_magic_stone is not None


# ============================================================================
# WEAPONS - giá bán 10000G (trừ training sword 100G)
# ============================================================================
WEAPON_PRICES: Dict[str, ItemPrice] = {
    "training_sword": ItemPrice(sell_gold=100),
    "boardsword": ItemPrice(sell_gold=10000),
    "saber": ItemPrice(sell_gold=10000),
    "scimitar": ItemPrice(sell_gold=10000),
    "longsword": ItemPrice(sell_gold=10000),
    "rapier": ItemPrice(sell_gold=10000),
    "dagger": ItemPrice(sell_gold=10000),
    "hookclaws": ItemPrice(sell_gold=10000),
    "misericorde": ItemPrice(sell_gold=10000),
    "wooden_staff": ItemPrice(sell_gold=10000),
    "wizard_rob": ItemPrice(sell_gold=10000),
    "crystal_sword": ItemPrice(sell_gold=10000),
    "scepter_of_arcane": ItemPrice(sell_gold=10000),
    "hammer": ItemPrice(sell_gold=10000),
    "mace": ItemPrice(sell_gold=10000),
    "holy_knuckle": ItemPrice(sell_gold=10000),
    "coded_spear": ItemPrice(sell_gold=10000),
}


# ============================================================================
# CORES - giá bán 10000G
# ============================================================================
CORE_PRICES: Dict[str, ItemPrice] = {
    "ruined_core": ItemPrice(sell_gold=10000),
    "martial_core": ItemPrice(sell_gold=10000),
    "precision_core": ItemPrice(sell_gold=10000),
    "arcane_core": ItemPrice(sell_gold=10000),
    "nova_core": ItemPrice(sell_gold=10000),
}


# ============================================================================
# RUNES - giá bán = 80% tổng giá trị (base 50 + upgrade costs)
# ============================================================================
def calculate_rune_sell_price(rune_type: RuneType, level: int) -> int:
    """
    Tính giá bán rune = 80% (50 + tổng upgrade cost)
    Ví dụ: lv7 = 50 + (10+20+40+80+160+320+640) = 1320 * 0.8 = 1056 magic stone
    """
    base_value = 50
    upgrade_total = sum(STONE_UPGRADE_COSTS.get(i, 0) for i in range(level))
    total_value = base_value + upgrade_total
    return int(total_value * 0.8)


# Base giá cho rune level 0
RUNE_BASE_PRICE = ItemPrice(sell_magic_stone=40)  # 50 * 0.8 = 40


# ============================================================================
# POTIONS
# ============================================================================
POTION_PRICES: Dict[str, ItemPrice] = {
    # Healing
    "minor_healing_potion": ItemPrice(buy_gold=200, sell_gold=100),
    "lesser_healing_potion": ItemPrice(buy_gold=1000, sell_gold=500),
    "healing_potion": ItemPrice(buy_gold=3000, sell_gold=1500),
    
    # Mana
    "minor_mana_potion": ItemPrice(buy_gold=200, sell_gold=100),
    "lesser_mana_potion": ItemPrice(buy_gold=1000, sell_gold=500),
    "mana_potion": ItemPrice(buy_gold=3000, sell_gold=1500),
    
    # Rejuvenation
    "minor_rejuvenation_potion": ItemPrice(buy_gold=300, sell_gold=150),
    "lesser_rejuvenation_potion": ItemPrice(buy_gold=1500, sell_gold=750),
    "rejuvenation_potion": ItemPrice(buy_gold=4500, sell_gold=2250),
    
    # Buff potions
    "potion_of_treasure_finding": ItemPrice(buy_gold=5000, sell_gold=2500),
    "potion_of_experience": ItemPrice(buy_gold=10000, sell_gold=5000),
    "purification_potion": ItemPrice(buy_gold=1000, sell_gold=500),
    
    # Rune expansion items (not tradeable)
    "core_expansion_rune": ItemPrice(buy_magic_stone=None, sell_magic_stone=None),
    "weapon_expansion_rune": ItemPrice(buy_magic_stone=None, sell_magic_stone=None),
}


# ============================================================================
# FOODS & RECIPES
# ============================================================================
FOOD_PRICES: Dict[str, ItemPrice] = {
    # Recipes
    "roasted_meat_recipe": ItemPrice(buy_gold=60000, sell_gold=1000),
    "boar_ribs_recipe": ItemPrice(buy_gold=60000, sell_gold=1000),
    "tuna_sashimi_recipe": ItemPrice(buy_gold=60000, sell_gold=1000),
    "grilled_tuna_recipe": ItemPrice(buy_gold=60000, sell_gold=1000),
    "tough_jerky_recipe": ItemPrice(buy_gold=60000, sell_gold=1000),
    "salad_recipe": ItemPrice(buy_gold=60000, sell_gold=1000),
    
    # Cooked foods
    "roasted_meat": ItemPrice(buy_gold=3000, sell_gold=1500),
    "boar_ribs": ItemPrice(buy_gold=3000, sell_gold=1500),
    "tuna_sashimi": ItemPrice(buy_gold=3000, sell_gold=1500),
    "grilled_tuna": ItemPrice(buy_gold=3000, sell_gold=1500),
    "tough_jerky": ItemPrice(buy_gold=3000, sell_gold=1500),
    "salad": ItemPrice(buy_gold=3000, sell_gold=1500),
}


# ============================================================================
# ORES
# ============================================================================
ORE_PRICES: Dict[str, ItemPrice] = {
    # Raw ores
    "coal": ItemPrice(sell_gold=1),
    "bronze_ore": ItemPrice(sell_gold=2),
    "tin_ore": ItemPrice(sell_gold=2),
    "silver_ore": ItemPrice(sell_gold=4),
    "thorium_ore": ItemPrice(sell_gold=4),
    "iron_ore": ItemPrice(sell_gold=5),
    "dark_iron_ore": ItemPrice(sell_gold=10),
    "true_silver_ore": ItemPrice(sell_gold=15),
    "gold_ore": ItemPrice(sell_gold=15),
    "fel_iron_ore": ItemPrice(sell_gold=20),
    "mithril_ore": ItemPrice(sell_gold=20),
    
    # Bars
    "bronze_bar": ItemPrice(sell_gold=10),
    "tin_bar": ItemPrice(sell_gold=10),
    "silver_bar": ItemPrice(sell_gold=20),
    "thorium_bar": ItemPrice(sell_gold=20),
    "iron_bar": ItemPrice(sell_gold=25),
    "dark_iron_bar": ItemPrice(sell_gold=50),
    "true_silver_bar": ItemPrice(sell_gold=75),
    "gold_bar": ItemPrice(sell_gold=75),
    "fel_iron_bar": ItemPrice(sell_gold=100),
    "mithril_bar": ItemPrice(sell_gold=100),
}


# ============================================================================
# WOODS
# ============================================================================
WOOD_PRICES: Dict[str, ItemPrice] = {
    # Raw woods
    "raw_wood": ItemPrice(sell_gold=4),
    "raw_redwood": ItemPrice(sell_gold=5),
    "raw_darkwood": ItemPrice(sell_gold=8),
    "raw_bloodwood": ItemPrice(sell_gold=10),
    
    # Processed woods
    "wood": ItemPrice(sell_gold=6),
    "redwood": ItemPrice(sell_gold=8),
    "darkwood": ItemPrice(sell_gold=12),
    "bloodwood": ItemPrice(sell_gold=15),
}


# ============================================================================
# MATERIALS
# ============================================================================
MATERIAL_PRICES: Dict[str, ItemPrice] = {
    # Herbs - all 2G
    "elderberry_leaves": ItemPrice(sell_gold=2),
    "nettle": ItemPrice(sell_gold=2),
    "thistle": ItemPrice(sell_gold=2),
    "chamomile": ItemPrice(sell_gold=2),
    "dandelion": ItemPrice(sell_gold=2),
    "poppy": ItemPrice(sell_gold=2),
    "valerian": ItemPrice(sell_gold=2),
    "eyebright": ItemPrice(sell_gold=2),
    "herb_paris": ItemPrice(sell_gold=2),
    "marigold": ItemPrice(sell_gold=2),
    "comfrey": ItemPrice(sell_gold=2),
    "feverfew": ItemPrice(sell_gold=2),
    "henbane": ItemPrice(sell_gold=2),
    "mint": ItemPrice(sell_gold=2),
    "sage": ItemPrice(sell_gold=2),
    "wormwood": ItemPrice(sell_gold=2),
    "belladonna": ItemPrice(sell_gold=2),
    "ginger": ItemPrice(sell_gold=2),
    "mandrake_root": ItemPrice(sell_gold=2),
    
    # Meats - all 10G
    "monster_meat": ItemPrice(sell_gold=10),
    "insect_meat": ItemPrice(sell_gold=10),
    "fowl": ItemPrice(sell_gold=10),
    "meat": ItemPrice(sell_gold=10),
    "low_grade_meat": ItemPrice(sell_gold=10),
    "medium_grade_meat": ItemPrice(sell_gold=10),
    "high_grade_meat": ItemPrice(sell_gold=10),
    "gourmet_meat": ItemPrice(sell_gold=10),
    
    # Leather and scales
    "light_leather": ItemPrice(sell_gold=20),
    "thin_scale": ItemPrice(sell_gold=20),
    "light_hide": ItemPrice(sell_gold=20),
    "light_monster_leather": ItemPrice(sell_gold=50),
    "thin_monster_scale": ItemPrice(sell_gold=50),
    "light_monster_hide": ItemPrice(sell_gold=50),
    "medium_leather": ItemPrice(sell_gold=100),
    "thick_scale": ItemPrice(sell_gold=100),
    "medium_hide": ItemPrice(sell_gold=100),
    "medium_monster_leather": ItemPrice(sell_gold=200),
    "thick_monster_scale": ItemPrice(sell_gold=200),
    "medium_monster_hide": ItemPrice(sell_gold=200),
}


# ============================================================================
# ACCESSORIES (Necklaces & Rings) - giá bán magic stones
# ============================================================================
ACCESSORY_PRICES: Dict[str, ItemPrice] = {
    # Necklaces
    "ruby_necklace": ItemPrice(sell_magic_stone=50),
    "sapphire_necklace": ItemPrice(sell_magic_stone=50),
    "emerald_necklace": ItemPrice(sell_magic_stone=50),
    "crystal_necklace": ItemPrice(sell_magic_stone=50),
    "amber_necklace": ItemPrice(sell_magic_stone=50),
    
    # Rings
    "ruby_ring": ItemPrice(sell_magic_stone=50),
    "sapphire_ring": ItemPrice(sell_magic_stone=50),
    "emerald_ring": ItemPrice(sell_magic_stone=50),
    "crystal_ring": ItemPrice(sell_magic_stone=50),
    "amber_ring": ItemPrice(sell_magic_stone=50),
}


# ============================================================================
# ARMOR - giá bán theo rarity và level (magic stones)
# ============================================================================
def calculate_armor_sell_price(rarity: Rarity, level: int) -> int:
    """
    Tính giá bán giáp theo rarity và level (magic stones)
    """
    # Xác định tier dựa trên level
    if 1 <= level <= 10:
        tier = 1
    elif 11 <= level <= 20:
        tier = 2
    elif 21 <= level <= 30:
        tier = 3
    elif 31 <= level <= 40:
        tier = 4
    else:  # 41-50
        tier = 5
    
    # Giá theo rarity và tier
    price_table = {
        Rarity.COMMON: {1: 1, 2: 2, 3: 3, 4: 4, 5: 5},
        Rarity.UNCOMMON: {1: 2, 2: 4, 3: 6, 4: 8, 5: 10},
        Rarity.RARE: {1: 3, 2: 6, 3: 9, 4: 12, 5: 15},
        Rarity.EPIC: {1: 4, 2: 8, 3: 12, 4: 16, 5: 20},
        Rarity.LEGENDARY: {1: 5, 2: 10, 3: 15, 4: 20, 5: 25},
        Rarity.UNIQUE: {1: 10, 2: 20, 3: 30, 4: 40, 5: 50},
    }
    
    return price_table.get(rarity, {}).get(tier, 1)


# ============================================================================
# ARMOR SETS - danh sách set và bonus
# ============================================================================
@dataclass
class ArmorSet:
    name: str
    pieces: list[str]  # Tên các mảnh giáp trong set
    bonus_2: Optional[str] = None  # Bonus khi trang bị 2/4
    bonus_4: Optional[str] = None  # Bonus khi trang bị 4/4


ARMOR_SETS: Dict[str, ArmorSet] = {
    "apprentice": ArmorSet(
        name="Apprentice Set",
        pieces=["apprentice_hat", "apprentice_robe", "apprentice_leggings", "apprentice_bracers"],
        bonus_2="int_percent:0.10",  # Tăng int 10%
        bonus_4="freeze_damage:0.03"  # Gây băng 3% máu tối đa kẻ địch (max lv*30)
    ),
    "scholar": ArmorSet(
        name="Scholar Set",
        pieces=["scholar_hat", "scholar_robe", "scholar_leggings", "scholar_bracers"],
        bonus_2="mp_percent:0.15",  # Tăng mana 15%
        bonus_4="mana_regen:0.04"  # Hồi 4% mana mỗi lượt
    ),
    "bandit": ArmorSet(
        name="Bandit Set",
        pieces=["bandit_mask", "bandit_vest", "bandit_leggings", "bandit_manchettes"],
        bonus_2="dex_percent:0.10",  # Tăng dex 10%
        bonus_4="crit_effect_stack:2"  # Chí mạng gán 2 stack hiệu ứng ngẫu nhiên
    ),
    "leather": ArmorSet(
        name="Leather Set",
        pieces=["leather_hood", "leather_tunic", "leather_pants", "leather_armbands"],
        bonus_2="speed_percent:0.15",  # Tăng speed 15%
        bonus_4="speed_advantage_damage:0.20"  # Speed cao hơn → +20% sát thương
    ),
    "guardian": ArmorSet(
        name="Guardian Set",
        pieces=["guardian_helmet", "guardian_cuirass", "guardian_legguards", "guardian_gloves"],
        bonus_2="fai_percent:0.10",  # Tăng fai 10%
        bonus_4="heal_boost:0.50"  # Tăng lượng hồi máu 50%
    ),
    "iron": ArmorSet(
        name="Iron Set",
        pieces=["iron_helmet", "iron_armor", "iron_trousers", "iron_gloves"],
        bonus_2="def_percent:0.15",  # Tăng def 15%
        bonus_4="reflect_damage:0.10"  # Phản 10% sát thương gây ra
    ),
    "knight": ArmorSet(
        name="Knight Set",
        pieces=["knight_helm", "knight_armor", "knight_legguards", "knight_gauntlets"],
        bonus_2="str_percent:0.10",  # Tăng str 10%
        bonus_4="hp_regen:0.04"  # Hồi 4% máu mỗi lượt
    ),
    "scaled": ArmorSet(
        name="Scaled Set",
        pieces=["scaled_helm", "scaled_armor", "scaled_greaves", "scaled_gauntlets"],
        bonus_2="res_percent:0.15",  # Tăng res 15%
        bonus_4="cleanse_effect:0.50"  # 50% xóa 1 hiệu ứng ngẫu nhiên mỗi lượt
    ),
    "traveler": ArmorSet(
        name="Traveler Set",
        pieces=["traveler_cap", "traveler_cape", "traveler_trousers", "traveler_gloves"],
        bonus_2=None,
        bonus_4=None
    ),
    "veteran": ArmorSet(
        name="Veteran Set",
        pieces=["veteran_helm", "veteran_chestplate", "veteran_greaves", "veteran_gauntlets"],
        bonus_2=None,
        bonus_4=None
    ),
}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_item_price(category: ItemCategory, item_name: str, **kwargs) -> ItemPrice:
    """
    Lấy giá của item theo category và tên
    
    Args:
        category: Loại item
        item_name: Tên item (lowercase, underscore)
        **kwargs: Thông tin thêm (rarity, level cho armor; level cho rune)
    
    Returns:
        ItemPrice object
    """
    item_key = item_name.lower().replace(" ", "_")
    
    if category == ItemCategory.WEAPON:
        return WEAPON_PRICES.get(item_key, ItemPrice())
    
    elif category == ItemCategory.CORE:
        return CORE_PRICES.get(item_key, ItemPrice())
    
    elif category == ItemCategory.RUNE:
        rune_level = kwargs.get("level", 0)
        if rune_level == 0:
            return RUNE_BASE_PRICE
        else:
            rune_type = kwargs.get("rune_type")
            if rune_type:
                sell_price = calculate_rune_sell_price(rune_type, rune_level)
                return ItemPrice(sell_magic_stone=sell_price)
            return RUNE_BASE_PRICE
    
    elif category == ItemCategory.POTION:
        return POTION_PRICES.get(item_key, ItemPrice())
    
    elif category in (ItemCategory.FOOD, ItemCategory.RECIPE):
        return FOOD_PRICES.get(item_key, ItemPrice())
    
    elif category == ItemCategory.ORE:
        return ORE_PRICES.get(item_key, ItemPrice())
    
    elif category == ItemCategory.WOOD:
        return WOOD_PRICES.get(item_key, ItemPrice())
    
    elif category == ItemCategory.MATERIAL:
        return MATERIAL_PRICES.get(item_key, ItemPrice())
    
    elif category == ItemCategory.ARMOR:
        rarity = kwargs.get("rarity", Rarity.COMMON)
        level = kwargs.get("level", 1)
        sell_price = calculate_armor_sell_price(rarity, level)
        return ItemPrice(sell_magic_stone=sell_price)
    
    elif category == ItemCategory.ACCESSORY:
        return ACCESSORY_PRICES.get(item_key, ItemPrice())
    
    return ItemPrice()


def get_armor_set_bonus(equipped_pieces: list[str]) -> Tuple[Optional[str], int, Optional[str], Optional[str]]:
    """
    Kiểm tra xem các mảnh giáp equipped có tạo thành set nào không
    
    Args:
        equipped_pieces: Danh sách tên các mảnh giáp đang trang bị
    
    Returns:
        Tuple (set_name, count, bonus_2, bonus_4)
    """
    equipped_set = set(p.lower().replace(" ", "_") for p in equipped_pieces)
    
    for set_key, armor_set in ARMOR_SETS.items():
        matching_count = sum(1 for piece in armor_set.pieces if piece in equipped_set)
        
        if matching_count >= 2:
            active_bonus_2 = armor_set.bonus_2 if matching_count >= 2 else None
            active_bonus_4 = armor_set.bonus_4 if matching_count >= 4 else None
            return armor_set.name, matching_count, active_bonus_2, active_bonus_4
    
    return None, 0, None, None
