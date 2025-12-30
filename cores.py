"""
Core catalog and instances with rune support.
Switching cores swaps base stats and detaches core runes.
"""

from dataclasses import dataclass, field
from typing import Dict, Optional

from equipment import EquipmentType
from runes import ItemRunes, RuneSystem, apply_core_runes_to_character
from stats import CharacterStats


@dataclass(frozen=True)
class CoreDefinition:
    name: str
    max_hp: int
    max_mp: int
    max_ts: int
    defense: int
    resistance: int
    speed: int

    def to_character_stats(self) -> CharacterStats:
        return CharacterStats(
            hp=self.max_hp,
            max_hp=self.max_hp,
            mp=self.max_mp,
            max_mp=self.max_mp,
            temporary_shield=self.max_ts,
            max_temporary_shield=self.max_ts,
            defense=self.defense,
            speed=self.speed,
            resistance_slash=self.resistance,
            resistance_impact=self.resistance,
            resistance_pierce=self.resistance,
            resistance_fire=self.resistance,
            resistance_poison=self.resistance,
            resistance_electric=self.resistance,
            resistance_frost=self.resistance,
        )


@dataclass
class CoreInstance:
    definition: CoreDefinition
    level: int = 1  # up to 30
    rune_system: Optional[RuneSystem] = None
    runes: ItemRunes = field(init=False)

    def __post_init__(self):
        system = self.rune_system or RuneSystem()
        self.runes = ItemRunes(item_type=EquipmentType.CORE, item_level=self.level, system=system)

    def base_stats(self) -> CharacterStats:
        return self.definition.to_character_stats()

    def detach_all_runes(self):
        for slot in self.runes.slots:
            slot.rune = None


CORE_CATALOG: Dict[str, CoreDefinition] = {
    "ruined_core": CoreDefinition(
        name="Ruined Core",
        max_hp=100,
        max_mp=30,
        max_ts=100,
        defense=0,
        resistance=0,
        speed=100,
    ),
    "martial_core": CoreDefinition(
        name="Martial Core",
        max_hp=200,
        max_mp=50,
        max_ts=150,
        defense=50,
        resistance=20,
        speed=120,
    ),
    "precision_core": CoreDefinition(
        name="Precision Core",
        max_hp=150,
        max_mp=80,
        max_ts=150,
        defense=20,
        resistance=40,
        speed=150,
    ),
    "arcane_core": CoreDefinition(
        name="Arcane Core",
        max_hp=120,
        max_mp=150,
        max_ts=150,
        defense=25,
        resistance=40,
        speed=110,
    ),
    "nova_core": CoreDefinition(
        name="Nova Core",
        max_hp=120,
        max_mp=120,
        max_ts=200,
        defense=40,
        resistance=50,
        speed=120,
    ),
}


def create_core(name: str, level: int = 1, rune_system: Optional[RuneSystem] = None) -> CoreInstance:
    key = name.lower().replace(" ", "_")
    if key not in CORE_CATALOG:
        raise ValueError(f"Core '{name}' not found in catalog")
    level = max(1, min(30, int(level)))
    return CoreInstance(definition=CORE_CATALOG[key], level=level, rune_system=rune_system)


def apply_core_to_character(core: CoreInstance, character: CharacterStats) -> Dict[str, Dict[str, float]]:
    """Apply a core: reset base stats to the core profile, then apply attached runes."""
    base = core.base_stats()

    character.max_hp = base.max_hp
    character.hp = min(base.max_hp, character.hp if character.hp > 0 else base.max_hp)
    character.max_mp = base.max_mp
    character.mp = min(base.max_mp, character.mp if character.mp > 0 else base.max_mp)
    character.max_temporary_shield = base.max_temporary_shield
    character.temporary_shield = min(base.max_temporary_shield, character.temporary_shield if character.temporary_shield > 0 else base.max_temporary_shield)
    character.defense = base.defense
    character.speed = base.speed

    character.resistance_slash = base.resistance_slash
    character.resistance_impact = base.resistance_impact
    character.resistance_pierce = base.resistance_pierce
    character.resistance_fire = base.resistance_fire
    character.resistance_poison = base.resistance_poison
    character.resistance_electric = base.resistance_electric
    character.resistance_frost = base.resistance_frost

    rune_report = apply_core_runes_to_character(character, core.runes)
    return {"runes": rune_report}


def swap_core(current: Optional[CoreInstance], new_core: CoreInstance, character: CharacterStats) -> Dict[str, object]:
    """Detach runes from the current core, then apply the new core and its runes."""
    if current:
        current.detach_all_runes()
    rune_report = apply_core_to_character(new_core, character)
    return {
        "core": new_core.definition.name,
        "runes": rune_report.get("runes", {}),
    }