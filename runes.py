"""
Rune system for RPG Discord Bot

Features:
- Rune catalog for CORE and WEAPON runes
- Per-rune levels (0-10 or limited), percent effects, and capacity cost
- Item runes manager with capacity tied to item level and global unlocks
- 8 rune slots per item, capacity gating by sum of rune costs
- Upgrade rune levels using Magic Stones (doubling schedule)
- Expansion runes to increase capacity for cores or weapons

Integration points (APIs provided):
- apply_core_runes_to_character(CharacterStats, ItemRunes)
- apply_weapon_runes_to_weapon(WeaponStats, ItemRunes)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple

from currencies import CurrencyWallet
from equipment import EquipmentType
from stats import CharacterStats
from weapon_stats import WeaponStats


class RuneCategory(Enum):
    CORE = "core"
    WEAPON = "weapon"


class RuneType(Enum):
    # CORE runes
    VITALITY = "vitality"
    HARDEN = "harden"
    SHIELD = "shield"
    ADVENTURE_SENSE = "adventure_sense"
    LIGHTNING_ROD = "lightning_rod"
    HEAT_UP = "heat_up"
    COLD_DOWN = "cold_down"
    ANTI_POISON = "anti_poison"
    ABSORB_MANA = "absorb_mana"
    MANA_CIRCLE = "mana_circle"
    RESTORATION = "restoration"
    STRENGTH = "strength"
    EFFICIENCY = "efficiency"
    BLOOD_SHIELD = "blood_shield"
    ARCANE_SHIELD = "arcane_shield"
    HASTY = "hasty"

    # WEAPON runes
    SHARPNESS = "sharpness"
    CRITICAL = "critical"
    OVERPOWER = "overpower"
    PROWESS = "prowess"
    SHARP_EDGE = "sharp_edge"
    SMASH = "smash"
    PENETRATE = "penetrate"
    FIRE = "fire"
    POISON = "poison"
    ELECTRIC = "electric"
    FROST = "frost"
    WEED_CUTTER = "weed_cutter"
    STAMP = "stamp"
    PAINFUL_ASSAULT = "painful_assault"
    POWER_OVERLOAD = "power_overload"
    ARCANE_LEECH = "arcane_leech"


# Magic Stone upgrade costs: cost to upgrade from current level to next
STONE_UPGRADE_COSTS: Dict[int, int] = {
    0: 10,
    1: 20,
    2: 40,
    3: 80,
    4: 160,
    5: 320,
    6: 640,
    7: 1280,
    8: 2560,
    9: 5120,
}


@dataclass(frozen=True)
class RuneLevelData:
    level: int    # 0..10
    percent: float  # effect strength in percent expressed as 0.09 for 9%
    capacity_cost: int  # rune capacity cost at this level


@dataclass
class Rune:
    """A rune with a level and effect curve."""
    category: RuneCategory
    rune_type: RuneType
    level: int = 0
    levels: Dict[int, RuneLevelData] = field(default_factory=dict)

    @property
    def name(self) -> str:
        return self.rune_type.value.replace("_", " ").title()

    def max_level(self) -> int:
        return max(self.levels.keys()) if self.levels else 0

    def current(self) -> RuneLevelData:
        lvl = max(0, min(self.level, self.max_level()))
        return self.levels[lvl]

    def percent(self) -> float:
        return self.current().percent

    def capacity_cost(self) -> int:
        return self.current().capacity_cost


@dataclass
class RuneSlot:
    index: int
    rune: Optional[Rune] = None

    def is_empty(self) -> bool:
        return self.rune is None


@dataclass
class RuneSystem:
    """Global unlocks that raise the minimum capacity across items."""
    unlocked_min5: bool = False
    unlocked_min10: bool = False

    def min_capacity_baseline(self) -> int:
        if self.unlocked_min10:
            return 10
        if self.unlocked_min5:
            return 5
        return 1

    def notify_item_level(self, level: int):
        """Call when any item reaches a level milestone to unlock baselines."""
        if level >= 25:
            self.unlocked_min10 = True
            self.unlocked_min5 = True
        elif level >= 5:
            self.unlocked_min5 = True


@dataclass
class ItemRunes:
    """Rune slots and capacity for an item (core or weapon)."""
    item_type: EquipmentType
    item_level: int
    system: RuneSystem
    extra_capacity: int = 0  # From expansion runes
    expansion_used: bool = False  # Track if expansion rune was used (limit 1 per item)
    slots: List[RuneSlot] = field(default_factory=list)

    def __post_init__(self):
        if not self.slots:
            self.slots = [RuneSlot(i) for i in range(8)]
        # Notify system for baseline unlocks
        self.system.notify_item_level(self.item_level)

    def capacity_limit(self) -> int:
        # Level-based capacity equals level (1→1, 5→5, 30→30) but never less than global baseline
        base = max(self.item_level, self.system.min_capacity_baseline())
        # If expansion rune was used, double the capacity permanently (scales with level)
        if self.expansion_used:
            return base * 2
        return base

    def used_capacity(self) -> int:
        return sum(slot.rune.capacity_cost() for slot in self.slots if slot.rune)

    def free_capacity(self) -> int:
        return max(0, self.capacity_limit() - self.used_capacity())

    def attach(self, rune: Rune) -> Tuple[bool, str]:
        """Attach a rune if there is a free slot and enough capacity."""
        # Check slots
        empty = next((s for s in self.slots if s.is_empty()), None)
        if not empty:
            return False, "No free rune slot (8 max)"
        # Check capacity
        if rune.capacity_cost() > self.free_capacity():
            return False, f"Insufficient capacity: need {rune.capacity_cost()}, free {self.free_capacity()}"
        empty.rune = rune
        return True, f"Attached {rune.name} (lvl {rune.level}, cost {rune.capacity_cost()})"

    def detach(self, slot_index: int) -> Tuple[bool, str]:
        if not (0 <= slot_index < len(self.slots)):
            return False, "Invalid slot index"
        slot = self.slots[slot_index]
        if slot.is_empty():
            return False, "Slot already empty"
        name = slot.rune.name
        slot.rune = None
        return True, f"Detached {name} from slot {slot_index}"

    def upgrade(self, slot_index: int, wallet: CurrencyWallet) -> Tuple[bool, str]:
        """Upgrade the rune in a slot using Magic Stones."""
        if not (0 <= slot_index < len(self.slots)):
            return False, "Invalid slot index"
        slot = self.slots[slot_index]
        if slot.is_empty():
            return False, "Slot empty"
        rune = slot.rune
        cur = rune.level
        max_lvl = rune.max_level()
        if cur >= max_lvl:
            return False, "Rune already at max level"
        cost = STONE_UPGRADE_COSTS.get(cur, None)
        if cost is None:
            return False, f"No upgrade cost defined for level {cur}"
        if not wallet.spend_magic_stone(cost):
            return False, f"Insufficient Magic Stones (need {cost})"
        # Tentative upgrade: verify capacity
        new_level = cur + 1
        new_rune = Rune(rune.category, rune.rune_type, new_level, rune.levels)
        extra_cost = new_rune.capacity_cost() - rune.capacity_cost()
        if extra_cost > self.free_capacity():
            # rollback wallet
            wallet.add_magic_stone(cost)
            return False, f"Upgrade would exceed capacity by {extra_cost - self.free_capacity()}"
        # apply upgrade
        slot.rune = new_rune
        return True, f"Upgraded {rune.name} to level {new_level} (spent {cost} stones)"

    def expand_capacity(self, amount: int = 1) -> int:
        """Increase capacity via expansion runes/items."""
        self.extra_capacity += max(0, int(amount))
        self.expansion_used = True
        return self.capacity_limit()


# ---------------------------------------------------------------------------
# Rune catalog builders
# ---------------------------------------------------------------------------

def _curve_linear_percent(start: float, step: float, levels: int, last_override: Optional[float] = None) -> Dict[int, float]:
    """Build percent per level: level 0 gets start, then +step per level."""
    out: Dict[int, float] = {}
    for lvl in range(levels):
        out[lvl] = start + step * lvl
    if last_override is not None:
        out[levels - 1] = last_override
    return out


def _linear_cost(start: int, step: int, levels: int) -> Dict[int, int]:
    out: Dict[int, int] = {}
    for lvl in range(levels):
        out[lvl] = start + step * lvl
    return out


def _build_levels(percent_map: Dict[int, float], cost_map: Dict[int, int]) -> Dict[int, RuneLevelData]:
    return {lvl: RuneLevelData(lvl, percent_map[lvl], cost_map[lvl]) for lvl in percent_map.keys()}


def build_core_rune(rtype: RuneType, level: int = 0) -> Rune:
    # Default patterns
    if rtype in (RuneType.VITALITY, RuneType.HARDEN, RuneType.SHIELD, RuneType.MANA_CIRCLE):
        perc = _curve_linear_percent(0.09, 0.09, 11, last_override=1.00)  # 9%, 18%, ..., 100%
        cost = _linear_cost(2, 1, 11)  # 2..12
        return Rune(RuneCategory.CORE, rtype, level, _build_levels(perc, cost))

    if rtype == RuneType.ADVENTURE_SENSE:
        perc = _curve_linear_percent(0.03, 0.03, 6)  # 3..18%
        cost = _linear_cost(2, 1, 6)
        return Rune(RuneCategory.CORE, rtype, level, _build_levels(perc, cost))

    if rtype in (RuneType.LIGHTNING_ROD, RuneType.HEAT_UP, RuneType.COLD_DOWN, RuneType.ANTI_POISON):
        perc = _curve_linear_percent(0.10, 0.10, 6)  # 10..60%
        cost = _linear_cost(3, 1, 6)
        return Rune(RuneCategory.CORE, rtype, level, _build_levels(perc, cost))

    if rtype in (RuneType.ABSORB_MANA, RuneType.RESTORATION):
        perc = _curve_linear_percent(0.01, 0.01, 4)  # 1..4%
        cost = _linear_cost(4, 1, 4)
        return Rune(RuneCategory.CORE, rtype, level, _build_levels(perc, cost))

    if rtype in (RuneType.STRENGTH, RuneType.EFFICIENCY):
        perc = _curve_linear_percent(0.04, 0.04, 6)  # 4..25%
        # cost increments 4..9
        cost = _linear_cost(4, 1, 6)
        return Rune(RuneCategory.CORE, rtype, level, _build_levels(perc, cost))

    if rtype in (RuneType.BLOOD_SHIELD, RuneType.ARCANE_SHIELD):
        perc = _curve_linear_percent(0.02, 0.02, 4)  # 2..8%
        cost = _linear_cost(4, 1, 4)
        return Rune(RuneCategory.CORE, rtype, level, _build_levels(perc, cost))

    if rtype == RuneType.HASTY:
        perc = _curve_linear_percent(0.10, 0.10, 6)  # 10..60%
        cost = _linear_cost(4, 1, 6)
        return Rune(RuneCategory.CORE, rtype, level, _build_levels(perc, cost))

    raise ValueError(f"Unsupported core rune type: {rtype}")


def build_weapon_rune(rtype: RuneType, level: int = 0) -> Rune:
    if rtype in (RuneType.SHARPNESS, RuneType.CRITICAL, RuneType.OVERPOWER):
        perc = _curve_linear_percent(0.11, 0.11, 11)  # 11..120%
        cost = _linear_cost(2, 1, 11)
        return Rune(RuneCategory.WEAPON, rtype, level, _build_levels(perc, cost))

    if rtype == RuneType.PROWESS:
        perc = _curve_linear_percent(0.15, 0.15, 6)  # 15..90%
        cost = _linear_cost(2, 1, 6)
        return Rune(RuneCategory.WEAPON, rtype, level, _build_levels(perc, cost))

    if rtype in (RuneType.SHARP_EDGE, RuneType.SMASH, RuneType.PENETRATE):
        perc = _curve_linear_percent(0.20, 0.20, 6)  # 20..120%
        cost = _linear_cost(4, 1, 6)
        return Rune(RuneCategory.WEAPON, rtype, level, _build_levels(perc, cost))

    if rtype in (RuneType.FIRE, RuneType.POISON, RuneType.ELECTRIC, RuneType.FROST):
        perc = _curve_linear_percent(0.15, 0.15, 6)  # 15..90%
        cost = _linear_cost(2, 1, 6)
        return Rune(RuneCategory.WEAPON, rtype, level, _build_levels(perc, cost))

    if rtype in (RuneType.WEED_CUTTER, RuneType.STAMP, RuneType.PAINFUL_ASSAULT):
        # Mixed: physical type + status chance
        perc = _curve_linear_percent(0.15, 0.15, 6)  # 15..90% for status chance
        cost = _linear_cost(4, 1, 6)
        return Rune(RuneCategory.WEAPON, rtype, level, _build_levels(perc, cost))

    if rtype == RuneType.POWER_OVERLOAD:
        perc = _curve_linear_percent(0.10, 0.10, 6)  # 10..60%
        cost = _linear_cost(8, 1, 6)
        return Rune(RuneCategory.WEAPON, rtype, level, _build_levels(perc, cost))

    if rtype == RuneType.ARCANE_LEECH:
        perc = _curve_linear_percent(0.02, 0.02, 6)  # 2..12%
        cost = _linear_cost(6, 1, 6)
        return Rune(RuneCategory.WEAPON, rtype, level, _build_levels(perc, cost))

    raise ValueError(f"Unsupported weapon rune type: {rtype}")


# ---------------------------------------------------------------------------
# Application helpers
# ---------------------------------------------------------------------------

def apply_core_runes_to_character(character: CharacterStats, item_runes: ItemRunes) -> Dict[str, float]:
    """
    Apply attached core runes to a character by modifying stats directly.
    Returns a report dict of applied modifiers (percent values where relevant).
    """
    report: Dict[str, float] = {}
    for slot in item_runes.slots:
        rune = slot.rune
        if not rune:
            continue
        pct = rune.percent()
        rt = rune.rune_type
        if rt == RuneType.VITALITY:
            character.max_hp = int(character.max_hp * (1 + pct))
            character.hp = min(character.hp, character.max_hp)
            report["vitality"] = pct
        elif rt == RuneType.HARDEN:
            character.defense = int(character.defense * (1 + pct))
            report["harden"] = pct
        elif rt == RuneType.SHIELD:
            # Increase max TS and refill proportionally
            character.max_temporary_shield = int(character.max_temporary_shield * (1 + pct))
            character.temporary_shield = min(character.temporary_shield, character.max_temporary_shield)
            report["shield"] = pct
        elif rt == RuneType.ADVENTURE_SENSE:
            # Track as a simple field on character for now (if exists)
            if hasattr(character, "loot_bonus_percent"):
                character.loot_bonus_percent += pct
            else:
                setattr(character, "loot_bonus_percent", pct)
            report["adventure_sense"] = pct
        elif rt == RuneType.LIGHTNING_ROD:
            character.resistance_electric = int(character.resistance_electric * (1 + pct))
            report["res_electric"] = pct
        elif rt == RuneType.HEAT_UP:
            character.resistance_fire = int(character.resistance_fire * (1 + pct))
            report["res_fire"] = pct
        elif rt == RuneType.COLD_DOWN:
            character.resistance_frost = int(character.resistance_frost * (1 + pct))
            report["res_frost"] = pct
        elif rt == RuneType.ANTI_POISON:
            character.resistance_poison = int(character.resistance_poison * (1 + pct))
            report["res_poison"] = pct
        elif rt == RuneType.ABSORB_MANA:
            # Store percent-on-turn for combat integration
            if hasattr(character, "rune_mana_restore_percent"):
                character.rune_mana_restore_percent += pct
            else:
                setattr(character, "rune_mana_restore_percent", pct)
            report["absorb_mana"] = pct
        elif rt == RuneType.MANA_CIRCLE:
            character.max_mp = int(character.max_mp * (1 + pct))
            character.mp = min(character.mp, character.max_mp)
            report["mana_circle"] = pct
        elif rt == RuneType.RESTORATION:
            if hasattr(character, "rune_hp_restore_percent"):
                character.rune_hp_restore_percent += pct
            else:
                setattr(character, "rune_hp_restore_percent", pct)
            report["restoration"] = pct
        elif rt == RuneType.STRENGTH:
            if hasattr(character, "skill_damage_bonus_percent"):
                character.skill_damage_bonus_percent += pct
            else:
                setattr(character, "skill_damage_bonus_percent", pct)
            report["strength"] = pct
        elif rt == RuneType.EFFICIENCY:
            if hasattr(character, "mana_cost_reduction_percent"):
                character.mana_cost_reduction_percent += pct
            else:
                setattr(character, "mana_cost_reduction_percent", pct)
            report["efficiency"] = pct
        elif rt == RuneType.BLOOD_SHIELD:
            if hasattr(character, "blood_shield_percent"):
                character.blood_shield_percent += pct
            else:
                setattr(character, "blood_shield_percent", pct)
            report["blood_shield"] = pct
        elif rt == RuneType.ARCANE_SHIELD:
            if hasattr(character, "arcane_shield_percent"):
                character.arcane_shield_percent += pct
            else:
                setattr(character, "arcane_shield_percent", pct)
            report["arcane_shield"] = pct
        elif rt == RuneType.HASTY:
            character.speed = int(character.speed * (1 + pct))
            report["hasty"] = pct
    return report


def apply_weapon_runes_to_weapon(weapon: WeaponStats, item_runes: ItemRunes) -> Dict[str, float]:
    """Apply weapon rune modifiers to WeaponStats."""
    report: Dict[str, float] = {}
    for slot in item_runes.slots:
        rune = slot.rune
        if not rune:
            continue
        pct = rune.percent()
        rt = rune.rune_type
        if rt == RuneType.SHARPNESS:
            weapon.attack = int(weapon.attack * (1 + pct))
            report["sharpness"] = pct
        elif rt == RuneType.CRITICAL:
            weapon.crit_chance = weapon.crit_chance * (1 + pct)
            report["critical"] = pct
        elif rt == RuneType.OVERPOWER:
            weapon.crit_damage = weapon.crit_damage * (1 + pct)
            report["overpower"] = pct
        elif rt == RuneType.PROWESS:
            weapon.status_chance = weapon.status_chance * (1 + pct)
            report["prowess"] = pct
        elif rt == RuneType.SHARP_EDGE:
            weapon.slash = int(weapon.slash * (1 + pct))
            report["sharp_edge"] = pct
        elif rt == RuneType.SMASH:
            weapon.impact = int(weapon.impact * (1 + pct))
            report["smash"] = pct
        elif rt == RuneType.PENETRATE:
            weapon.pierce = int(weapon.pierce * (1 + pct))
            report["penetrate"] = pct
        elif rt == RuneType.FIRE:
            weapon.fire = int(weapon.fire * (1 + pct))
            report["fire"] = pct
        elif rt == RuneType.POISON:
            weapon.poison = int(weapon.poison * (1 + pct))
            report["poison"] = pct
        elif rt == RuneType.ELECTRIC:
            weapon.electric = int(weapon.electric * (1 + pct))
            report["electric"] = pct
        elif rt == RuneType.FROST:
            weapon.frost = int(weapon.frost * (1 + pct))
            report["frost"] = pct
        elif rt == RuneType.WEED_CUTTER:
            weapon.slash = int(weapon.slash * (1 + 0.01 * (pct * 100)))  # convert % to multiplier
            weapon.status_chance = weapon.status_chance * (1 + pct)
            report["weed_cutter"] = pct
        elif rt == RuneType.STAMP:
            weapon.impact = int(weapon.impact * (1 + 0.01 * (pct * 100)))
            weapon.status_chance = weapon.status_chance * (1 + pct)
            report["stamp"] = pct
        elif rt == RuneType.PAINFUL_ASSAULT:
            weapon.pierce = int(weapon.pierce * (1 + 0.01 * (pct * 100)))
            weapon.status_chance = weapon.status_chance * (1 + pct)
            report["painful_assault"] = pct
        elif rt == RuneType.POWER_OVERLOAD:
            # Note: actual damage multiplier should use target status count; here we store for later use
            if hasattr(weapon, "power_overload_percent"):
                weapon.power_overload_percent += pct
            else:
                setattr(weapon, "power_overload_percent", pct)
            report["power_overload"] = pct
        elif rt == RuneType.ARCANE_LEECH:
            if hasattr(weapon, "arcane_leech_percent"):
                weapon.arcane_leech_percent += pct
            else:
                setattr(weapon, "arcane_leech_percent", pct)
            report["arcane_leech"] = pct
    return report


# ---------------------------------------------------------------------------
# Simple demo & test helper
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Basic sanity demo
    wallet = CurrencyWallet(gold=0, magic_stone=10000)
    system = RuneSystem()
    # Core at level 4 should baseline to 5 after we notify a lvl5 item
    core_runes = ItemRunes(item_type=EquipmentType.CORE, item_level=4, system=system)
    # Unlock baseline by notifying a separate item
    system.notify_item_level(5)
    print("Capacity limit (lv4, baseline 5):", core_runes.capacity_limit())
    # Attach Vitality lv0
    vit = build_core_rune(RuneType.VITALITY, level=0)
    ok, msg = core_runes.attach(vit)
    print("Attach Vitality:", ok, msg, "free", core_runes.free_capacity())
    # Upgrade Vitality to level 3
    for _ in range(3):
        ok, msg = core_runes.upgrade(0, wallet)
        print("Upgrade:", ok, msg, "wallet", wallet.info(), "free", core_runes.free_capacity())
