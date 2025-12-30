"""
Weapon catalog and instances with rune support.
- Static weapon definitions from spec
- Each weapon holds its own rune slots (ItemRunes) so swapping weapons detaches runes automatically.
"""

from dataclasses import dataclass, field
from typing import Dict, Optional

from equipment import EquipmentType
from runes import ItemRunes, RuneSystem
from weapon_stats import WeaponStats


@dataclass(frozen=True)
class Scaling:
    str_mult: float = 0.0
    dex_mult: float = 0.0
    int_mult: float = 0.0
    fai_mult: float = 0.0
    str_grade: str = "-"
    dex_grade: str = "-"
    int_grade: str = "-"
    fai_grade: str = "-"


@dataclass(frozen=True)
class Requirements:
    str_req: int = 0
    dex_req: int = 0
    int_req: int = 0
    fai_req: int = 0

    def meets(self, stats: Dict[str, int]) -> bool:
        return (
            stats.get("str", 0) >= self.str_req
            and stats.get("dex", 0) >= self.dex_req
            and stats.get("int", 0) >= self.int_req
            and stats.get("fai", 0) >= self.fai_req
        )


@dataclass(frozen=True)
class WeaponDefinition:
    name: str
    slash: int
    impact: int
    pierce: int
    crit_chance_percent: float
    crit_damage_percent: float
    status_chance_percent: float
    scaling: Scaling
    requirements: Requirements

    def to_stats(self, character_stats: Optional[Dict[str, int]] = None) -> WeaponStats:
        """
        Convert to WeaponStats, applying stat scaling if character stats provided.
        
        Scaling formula: base_attack + (scaling_sum * 2)
        where scaling_sum = str*str_mult + dex*dex_mult + int*int_mult + fai*fai_mult
        """
        base_attack = self.slash + self.impact + self.pierce
        
        # Apply stat scaling if character stats provided
        if character_stats:
            str_val = character_stats.get("str", 0)
            dex_val = character_stats.get("dex", 0)
            int_val = character_stats.get("int", 0)
            fai_val = character_stats.get("fai", 0)
            
            scaling_sum = (
                str_val * self.scaling.str_mult +
                dex_val * self.scaling.dex_mult +
                int_val * self.scaling.int_mult +
                fai_val * self.scaling.fai_mult
            )
            scaling_bonus = int(scaling_sum)
            
            # Distribute scaling bonus proportionally across damage types
            total_attack = base_attack + scaling_bonus
            slash_scaled = int(self.slash * total_attack / base_attack)
            impact_scaled = int(self.impact * total_attack / base_attack)
            pierce_scaled = int(self.pierce * total_attack / base_attack)
        else:
            total_attack = base_attack
            slash_scaled = self.slash
            impact_scaled = self.impact
            pierce_scaled = self.pierce
        
        return WeaponStats(
            attack=total_attack,
            slash=slash_scaled,
            impact=impact_scaled,
            pierce=pierce_scaled,
            crit_chance=self.crit_chance_percent / 100.0,
            crit_damage=self.crit_damage_percent / 100.0,
            status_chance=self.status_chance_percent / 100.0,
        )


@dataclass
class WeaponInstance:
    definition: WeaponDefinition
    level: int = 1  # 1-30
    rune_system: Optional[RuneSystem] = None
    runes: ItemRunes = field(init=False)
    character_stats: Optional[Dict[str, int]] = None  # For stat scaling

    def __post_init__(self):
        system = self.rune_system or RuneSystem()
        self.runes = ItemRunes(item_type=EquipmentType.WEAPON, item_level=self.level, system=system)

    def stats(self) -> WeaponStats:
        return self.definition.to_stats(self.character_stats)

    def detach_all_runes(self):
        for slot in self.runes.slots:
            slot.rune = None


# ---------------------------------------------------------------------------
# Grade helper
# ---------------------------------------------------------------------------

def grade(letter: str, percent: float) -> Scaling:
    return Scaling(str_grade=letter if letter in ["C", "D", "E", "B", "A", "S"] else letter,
                   dex_grade=letter if False else "-")


# ---------------------------------------------------------------------------
# Catalog definitions
# ---------------------------------------------------------------------------

def _scale(strg=0.0, str_grade="-", dex=0.0, dex_grade="-", intv=0.0, int_grade="-", fai=0.0, fai_grade="-") -> Scaling:
    return Scaling(str_mult=strg, dex_mult=dex, int_mult=intv, fai_mult=fai,
                   str_grade=str_grade, dex_grade=dex_grade, int_grade=int_grade, fai_grade=fai_grade)


def _req(strr=0, dex=0, intl=0, fai=0) -> Requirements:
    return Requirements(str_req=strr, dex_req=dex, int_req=intl, fai_req=fai)


WEAPON_CATALOG: Dict[str, WeaponDefinition] = {
    # STR
    "training_sword": WeaponDefinition(
        name="Training Sword",
        slash=5, impact=10, pierce=5,
        crit_chance_percent=5, crit_damage_percent=150, status_chance_percent=5,
        scaling=_scale(strg=0.0, str_grade="-", dex=0.0, dex_grade="-"),
        requirements=_req()
    ),
    "boardsword": WeaponDefinition(
        name="Boardsword",
        slash=35, impact=5, pierce=20,
        crit_chance_percent=10, crit_damage_percent=150, status_chance_percent=12,
        scaling=_scale(strg=0.50, str_grade="C", dex=0.30, dex_grade="D"),
        requirements=_req(strr=20, dex=10)
    ),
    "saber": WeaponDefinition(
        name="Saber",
        slash=40, impact=5, pierce=15,
        crit_chance_percent=8, crit_damage_percent=180, status_chance_percent=15,
        scaling=_scale(strg=0.45, str_grade="C", dex=0.40, dex_grade="D"),
        requirements=_req(strr=18, dex=18)
    ),
    "scimitar": WeaponDefinition(
        name="Scimitar",
        slash=45, impact=5, pierce=5,
        crit_chance_percent=12, crit_damage_percent=150, status_chance_percent=18,
        scaling=_scale(strg=0.55, str_grade="C", dex=0.30, dex_grade="D"),
        requirements=_req(strr=24, dex=16)
    ),
    "longsword": WeaponDefinition(
        name="Longsword",
        slash=60, impact=5, pierce=5,
        crit_chance_percent=15, crit_damage_percent=200, status_chance_percent=20,
        scaling=_scale(strg=0.70, str_grade="C", dex=0.0, dex_grade="-"),
        requirements=_req(strr=54)
    ),

    # DEX
    "rapier": WeaponDefinition(
        name="Rapier",
        slash=5, impact=5, pierce=50,
        crit_chance_percent=20, crit_damage_percent=150, status_chance_percent=8,
        scaling=_scale(strg=0.25, str_grade="D", dex=0.60, dex_grade="B"),
        requirements=_req(strr=12, dex=26)
    ),
    "dagger": WeaponDefinition(
        name="Dagger",
        slash=15, impact=0, pierce=35,
        crit_chance_percent=18, crit_damage_percent=150, status_chance_percent=10,
        scaling=_scale(strg=0.25, str_grade="C", dex=0.45, dex_grade="D"),
        requirements=_req(strr=10, dex=20)
    ),
    "hookclaws": WeaponDefinition(
        name="Hookclaws",
        slash=40, impact=0, pierce=15,
        crit_chance_percent=10, crit_damage_percent=200, status_chance_percent=18,
        scaling=_scale(strg=0.25, str_grade="D", dex=0.50, dex_grade="C"),
        requirements=_req(strr=16, dex=28)
    ),
    "misericorde": WeaponDefinition(
        name="Miséricorde",
        slash=40, impact=0, pierce=20,
        crit_chance_percent=22, crit_damage_percent=200, status_chance_percent=18,
        scaling=_scale(strg=0.25, str_grade="D", dex=0.65, dex_grade="B"),
        requirements=_req(strr=16, dex=36)
    ),

    # INT
    "wooden_staff": WeaponDefinition(
        name="Wooden Staff",
        slash=0, impact=45, pierce=5,
        crit_chance_percent=5, crit_damage_percent=150, status_chance_percent=18,
        scaling=_scale(strg=0.15, str_grade="E", dex=0.0, dex_grade="-", intv=0.55, int_grade="C"),
        requirements=_req(strr=5, intl=25)
    ),
    "wizard_rob": WeaponDefinition(
        name="Wizard Rob",
        slash=0, impact=55, pierce=5,
        crit_chance_percent=8, crit_damage_percent=150, status_chance_percent=20,
        scaling=_scale(strg=0.15, str_grade="E", dex=0.0, dex_grade="-", intv=0.65, int_grade="B"),
        requirements=_req(strr=10, intl=30)
    ),
    "crystal_sword": WeaponDefinition(
        name="Crystal Sword",
        slash=50, impact=5, pierce=5,
        crit_chance_percent=18, crit_damage_percent=150, status_chance_percent=15,
        scaling=_scale(strg=0.05, str_grade="E", dex=0.15, dex_grade="E", intv=0.55, int_grade="C"),
        requirements=_req(strr=5, dex=10, intl=30)
    ),
    "scepter_of_arcane": WeaponDefinition(
        name="Scepter of Arcane",
        slash=5, impact=65, pierce=5,
        crit_chance_percent=10, crit_damage_percent=150, status_chance_percent=25,
        scaling=_scale(strg=0.15, str_grade="E", dex=0.0, dex_grade="-", intv=0.65, int_grade="B"),
        requirements=_req(strr=10, intl=45)
    ),

    # FAI
    "hammer": WeaponDefinition(
        name="Hammer",
        slash=10, impact=40, pierce=10,
        crit_chance_percent=10, crit_damage_percent=200, status_chance_percent=10,
        scaling=_scale(strg=0.15, str_grade="E", dex=0.0, dex_grade="-", intv=0.0, int_grade="-", fai=0.45, fai_grade="C"),
        requirements=_req(strr=10, fai=20)
    ),
    "mace": WeaponDefinition(
        name="Mace",
        slash=20, impact=40, pierce=5,
        crit_chance_percent=10, crit_damage_percent=150, status_chance_percent=8,
        scaling=_scale(strg=0.15, str_grade="D", dex=0.0, dex_grade="-", intv=0.0, int_grade="-", fai=0.55, fai_grade="C"),
        requirements=_req(strr=15, fai=30)
    ),
    "holy_knuckle": WeaponDefinition(
        name="Holy Knuckle",
        slash=5, impact=50, pierce=5,
        crit_chance_percent=15, crit_damage_percent=200, status_chance_percent=15,
        scaling=_scale(strg=0.10, str_grade="E", dex=0.10, dex_grade="E", intv=0.0, int_grade="-", fai=0.50, fai_grade="C"),
        requirements=_req(strr=5, dex=10, fai=30)
    ),
    "coded_spear": WeaponDefinition(
        name="Coded Spear",
        slash=5, impact=5, pierce=60,
        crit_chance_percent=18, crit_damage_percent=200, status_chance_percent=8,
        scaling=_scale(strg=0.10, str_grade="E", dex=0.10, dex_grade="E", intv=0.0, int_grade="-", fai=0.65, fai_grade="B"),
        requirements=_req(strr=9, dex=6, fai=40)
    ),
}


def create_weapon(name: str, level: int = 1, rune_system: Optional[RuneSystem] = None) -> WeaponInstance:
    key = name.lower().replace(" ", "_")
    if key not in WEAPON_CATALOG:
        raise ValueError(f"Weapon '{name}' not found in catalog")
    level = max(1, min(30, int(level)))
    return WeaponInstance(definition=WEAPON_CATALOG[key], level=level, rune_system=rune_system)