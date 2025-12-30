"""
Consumable items: potions và foods với các hiệu ứng buff
"""

from dataclasses import dataclass
from typing import Optional
from enum import Enum


class BuffType(Enum):
    """Loại buff từ consumables"""
    # Instant effects (potions)
    HEAL_HP = "heal_hp"  # Hồi máu ngay
    HEAL_MP = "heal_mp"  # Hồi mana ngay
    CLEANSE = "cleanse"  # Xóa debuff và DoT
    
    # Timed buffs (potions & foods)
    TREASURE_FINDING = "treasure_finding"  # Tăng loot drop
    EXPERIENCE_BOOST = "experience_boost"  # Tăng exp nhận
    DAMAGE_BOOST = "damage_boost"  # Tăng sát thương gây ra
    DAMAGE_REDUCTION = "damage_reduction"  # Giảm sát thương nhận
    SPEED_BOOST = "speed_boost"  # Tăng speed
    DEF_RES_BOOST = "def_res_boost"  # Tăng def và res
    
    # Rune expansion (instant, permanent)
    CORE_EXPANSION = "core_expansion"  # Tăng rune capacity của core
    WEAPON_EXPANSION = "weapon_expansion"  # Tăng rune capacity của weapon


@dataclass
class ConsumableEffect:
    """Hiệu ứng của consumable item"""
    buff_type: BuffType
    value: float  # Giá trị (có thể là số cố định hoặc %)
    percent_max: Optional[float] = None  # % của max stat (cho healing)
    duration_minutes: Optional[int] = None  # Thời gian buff (phút), None = instant
    
    def apply_healing(self, current: int, max_stat: int) -> int:
        """Tính lượng hồi cho HP/MP"""
        flat_heal = int(self.value)
        percent_heal = int(max_stat * (self.percent_max or 0.0))
        total_heal = flat_heal + percent_heal
        return min(current + total_heal, max_stat)


# ============================================================================
# POTION EFFECTS
# ============================================================================
POTION_EFFECTS = {
    # Healing Potions
    "minor_healing_potion": ConsumableEffect(
        buff_type=BuffType.HEAL_HP,
        value=50,
        percent_max=0.08
    ),
    "lesser_healing_potion": ConsumableEffect(
        buff_type=BuffType.HEAL_HP,
        value=250,
        percent_max=0.12
    ),
    "healing_potion": ConsumableEffect(
        buff_type=BuffType.HEAL_HP,
        value=750,
        percent_max=0.16
    ),
    
    # Mana Potions
    "minor_mana_potion": ConsumableEffect(
        buff_type=BuffType.HEAL_MP,
        value=50,
        percent_max=0.08
    ),
    "lesser_mana_potion": ConsumableEffect(
        buff_type=BuffType.HEAL_MP,
        value=250,
        percent_max=0.12
    ),
    "mana_potion": ConsumableEffect(
        buff_type=BuffType.HEAL_MP,
        value=750,
        percent_max=0.16
    ),
    
    # Rejuvenation Potions (healing cả HP và MP)
    "minor_rejuvenation_potion": [
        ConsumableEffect(buff_type=BuffType.HEAL_HP, value=30, percent_max=0.06),
        ConsumableEffect(buff_type=BuffType.HEAL_MP, value=30, percent_max=0.06),
    ],
    "lesser_rejuvenation_potion": [
        ConsumableEffect(buff_type=BuffType.HEAL_HP, value=150, percent_max=0.09),
        ConsumableEffect(buff_type=BuffType.HEAL_MP, value=150, percent_max=0.09),
    ],
    "rejuvenation_potion": [
        ConsumableEffect(buff_type=BuffType.HEAL_HP, value=450, percent_max=0.12),
        ConsumableEffect(buff_type=BuffType.HEAL_MP, value=450, percent_max=0.12),
    ],
    
    # Buff Potions
    "potion_of_treasure_finding": ConsumableEffect(
        buff_type=BuffType.TREASURE_FINDING,
        value=0.20,  # +20% loot
        duration_minutes=20
    ),
    "potion_of_experience": ConsumableEffect(
        buff_type=BuffType.EXPERIENCE_BOOST,
        value=0.20,  # +20% exp
        duration_minutes=20
    ),
    "purification_potion": ConsumableEffect(
        buff_type=BuffType.CLEANSE,
        value=1.0  # Xóa tất cả debuff/DoT
    ),
}


# ============================================================================
# RUNE EXPANSION ITEMS
# ============================================================================
RUNE_EXPANSION_EFFECTS = {
    "core_expansion_rune": ConsumableEffect(
        buff_type=BuffType.CORE_EXPANSION,
        value=1.0  # Doubles current capacity (multiplier)
    ),
    "weapon_expansion_rune": ConsumableEffect(
        buff_type=BuffType.WEAPON_EXPANSION,
        value=1.0  # Doubles current capacity (multiplier)
    ),
}


# ============================================================================
# FOOD EFFECTS
# ============================================================================
FOOD_EFFECTS = {
    "roasted_meat": ConsumableEffect(
        buff_type=BuffType.DAMAGE_BOOST,
        value=0.15,  # +15% sát thương
        duration_minutes=30
    ),
    "boar_ribs": [
        ConsumableEffect(buff_type=BuffType.DAMAGE_BOOST, value=0.10, duration_minutes=30),
        ConsumableEffect(buff_type=BuffType.SPEED_BOOST, value=0.08, duration_minutes=30),
    ],
    "tuna_sashimi": ConsumableEffect(
        buff_type=BuffType.DAMAGE_REDUCTION,
        value=0.15,  # -15% sát thương nhận
        duration_minutes=30
    ),
    "grilled_tuna": [
        ConsumableEffect(buff_type=BuffType.DAMAGE_REDUCTION, value=0.10, duration_minutes=30),
        ConsumableEffect(buff_type=BuffType.SPEED_BOOST, value=0.08, duration_minutes=30),
    ],
    "tough_jerky": ConsumableEffect(
        buff_type=BuffType.DEF_RES_BOOST,
        value=0.15,  # +15% def và res
        duration_minutes=30
    ),
    "salad": [
        ConsumableEffect(buff_type=BuffType.DEF_RES_BOOST, value=0.15, duration_minutes=30),
        ConsumableEffect(buff_type=BuffType.SPEED_BOOST, value=0.08, duration_minutes=30),
    ],
}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_consumable_effects(item_name: str):
    """
    Lấy hiệu ứng của consumable item
    
    Returns:
        ConsumableEffect hoặc list[ConsumableEffect] hoặc None
    """
    item_key = item_name.lower().replace(" ", "_")
    
    # Check potions first
    if item_key in POTION_EFFECTS:
        return POTION_EFFECTS[item_key]
    
    # Check foods
    if item_key in FOOD_EFFECTS:
        return FOOD_EFFECTS[item_key]
    
    # Check rune expansion items
    if item_key in RUNE_EXPANSION_EFFECTS:
        return RUNE_EXPANSION_EFFECTS[item_key]
    
    return None


def apply_consumable(item_name: str, character, core=None, weapon=None) -> dict:
    """
    Áp dụng hiệu ứng consumable vào character
    
    Args:
        item_name: Tên item
        character: CharacterStats object
        core: CoreInstance object (for core expansion rune)
        weapon: WeaponInstance object (for weapon expansion rune)
    
    Returns:
        dict với thông tin kết quả
    """
    effects = get_consumable_effects(item_name)
    if not effects:
        return {"success": False, "message": "Item không có hiệu ứng"}
    
    # Normalize to list
    if not isinstance(effects, list):
        effects = [effects]
    
    results = []
    
    for effect in effects:
        if effect.buff_type == BuffType.HEAL_HP:
            old_hp = character.hp
            character.hp = effect.apply_healing(character.hp, character.max_hp)
            healed = character.hp - old_hp
            results.append(f"Hồi {healed} HP")
        
        elif effect.buff_type == BuffType.HEAL_MP:
            old_mp = character.mp
            character.mp = effect.apply_healing(character.mp, character.max_mp)
            restored = character.mp - old_mp
            results.append(f"Hồi {restored} MP")
        
        elif effect.buff_type == BuffType.CLEANSE:
            # Xóa DEBUFF và DoT effects (slash, impact, poison, fire, etc.)
            # KHÔNG xóa các buff từ foods/potions (active_buffs)
            character.effects.effects.clear()  # Xóa effect stacks (Physical/Elemental/Combo)
            character.active_effects.clear()   # Xóa DoT damage payloads
            results.append("Đã xóa tất cả debuff và hiệu ứng sát thương")
        
        elif effect.buff_type == BuffType.CORE_EXPANSION:
            # Double core rune capacity (limit: 1 per core, CORE ONLY)
            if not core:
                return {"success": False, "message": "Cần có Core để sử dụng Core Expansion Rune"}
            if weapon:
                return {"success": False, "message": "Core Expansion Rune chỉ dùng cho Core, không dùng cho Weapon"}
            if core.runes.expansion_used:
                return {"success": False, "message": "Core này đã sử dụng Expansion Rune rồi (giới hạn 1 lần)"}
            current_capacity = core.runes.capacity_limit()
            # Double the extra capacity (base capacity stays tied to item level)
            double_amount = current_capacity
            new_capacity = core.runes.expand_capacity(double_amount)
            results.append(f"Core capacity tăng gấp đôi: {current_capacity} → {new_capacity}")
        
        elif effect.buff_type == BuffType.WEAPON_EXPANSION:
            # Double weapon rune capacity (limit: 1 per weapon, WEAPON ONLY)
            if not weapon:
                return {"success": False, "message": "Cần có Weapon để sử dụng Weapon Expansion Rune"}
            if core:
                return {"success": False, "message": "Weapon Expansion Rune chỉ dùng cho Weapon, không dùng cho Core"}
            if weapon.runes.expansion_used:
                return {"success": False, "message": "Weapon này đã sử dụng Expansion Rune rồi (giới hạn 1 lần)"}
            current_capacity = weapon.runes.capacity_limit()
            # Double the extra capacity
            double_amount = current_capacity
            new_capacity = weapon.runes.expand_capacity(double_amount)
            results.append(f"Weapon capacity tăng gấp đôi: {current_capacity} → {new_capacity}")
        
        elif effect.duration_minutes:
            # Timed buff - lưu vào character (cần thêm buff system)
            buff_desc = f"+{effect.value*100:.0f}% {effect.buff_type.value} ({effect.duration_minutes}p)"
            results.append(f"Buff: {buff_desc}")
            
            # Store buff info (requires buff tracking system)
            if not hasattr(character, "active_buffs"):
                character.active_buffs = {}
            character.active_buffs[effect.buff_type.value] = {
                "value": effect.value,
                "duration": effect.duration_minutes,
                "expires_at": None  # Set by game time system
            }
    
    return {
        "success": True,
        "message": " | ".join(results),
        "effects": results
    }
