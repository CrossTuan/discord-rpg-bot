"""
Weapon stats and effect calculations for the RPG Discord bot.
All formulas follow the user's RPG spec (VN notes) but keep code in English for clarity.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, Tuple

# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------
class PhysicalEffect(Enum):
    SLASH = "slash"
    IMPACT = "impact"
    PIERCE = "pierce"


class ElementalEffect(Enum):
    FIRE = "fire"
    POISON = "poison"
    ELECTRIC = "electric"
    FROST = "frost"


class ComboEffect(Enum):
    TOXIC = "toxic"           # Fire + Poison
    RADIATION = "radiation"   # Fire + Electric
    BLAST = "blast"           # Fire + Frost
    CORROSIVE = "corrosive"   # Poison + Electric
    FROSTBITE = "frostbite"   # Poison + Frost
    PARALYSIS = "paralysis"   # Electric + Frost


class EffectCategory(Enum):
    PHYSICAL = "physical"
    ELEMENTAL = "elemental"
    COMBO = "combo"


# ---------------------------------------------------------------------------
# Stack state with 3-turn decay
# ---------------------------------------------------------------------------
@dataclass
class EffectState:
    """Track stacks with a 3-turn timeout unless refreshed."""

    effect: Enum
    stacks: int = 0
    max_stacks: int = 10
    turns_since_last_apply: int = 0
    duration_turns: int = 3

    def apply(self, add: int = 1) -> int:
        """Add stacks and reset the decay timer."""
        self.stacks = min(self.stacks + add, self.max_stacks)
        self.turns_since_last_apply = 0
        return self.stacks

    def tick(self) -> bool:
        """
        Advance one turn. Return True if the effect expired this tick.
        If no new stack is applied for `duration_turns`, stacks drop to 0.
        """
        if self.stacks <= 0:
            return False

        self.turns_since_last_apply += 1
        if self.turns_since_last_apply >= self.duration_turns:
            self.stacks = 0
            self.turns_since_last_apply = 0
            return True
        return False

    def is_active(self) -> bool:
        return self.stacks > 0


class EffectTracker:
    """Manage multiple EffectState entries with shared decay rules."""

    def __init__(self, duration_turns: int = 3, max_stacks: int = 10):
        self.duration_turns = duration_turns
        self.max_stacks = max_stacks
        self.effects: Dict[str, EffectState] = {}

    def apply(self, effect: Enum, stacks: int = 1) -> EffectState:
        key = effect.value
        state = self.effects.get(key)
        if state is None:
            state = EffectState(effect=effect, max_stacks=self.max_stacks, duration_turns=self.duration_turns)
            self.effects[key] = state
        state.apply(stacks)
        return state

    def tick(self) -> Dict[str, EffectState]:
        """Advance one turn and remove expired effects; return expired mapping."""
        expired: Dict[str, EffectState] = {}
        for key, state in list(self.effects.items()):
            if state.tick():
                expired[key] = state
                del self.effects[key]
        return expired

    def get_stacks(self, effect: Enum) -> int:
        state = self.effects.get(effect.value)
        return state.stacks if state else 0

    def is_active(self, effect: Enum) -> bool:
        return self.get_stacks(effect) > 0


# ---------------------------------------------------------------------------
# Resistances
# ---------------------------------------------------------------------------
@dataclass
class ResistanceProfile:
    """Target resistances for all effect types (0 by default)."""

    # Physical
    slash: int = 0
    impact: int = 0
    pierce: int = 0

    # Elemental
    fire: int = 0
    poison: int = 0
    electric: int = 0
    frost: int = 0

    # Combo
    toxic: int = 0
    radiation: int = 0
    blast: int = 0
    corrosive: int = 0
    frostbite: int = 0
    paralysis: int = 0

    def get(self, effect) -> int:
        """Get resistance value for any effect enum."""
        name = effect.value if isinstance(effect, Enum) else str(effect)
        return getattr(self, name, 0)


# ---------------------------------------------------------------------------
# Weapon damage definition
# ---------------------------------------------------------------------------
@dataclass
class WeaponStats:
    """Weapon stats including damage distribution and status data."""

    # Base attack for reference (can be summed from parts)
    attack: int

    # Physical damage split
    slash: int = 0
    impact: int = 0
    pierce: int = 0

    # Elemental damage split
    fire: int = 0
    poison: int = 0
    electric: int = 0
    frost: int = 0

    # Combo damage (if weapon has innate combined elements)
    toxic: int = 0
    radiation: int = 0
    blast: int = 0
    corrosive: int = 0
    frostbite: int = 0
    paralysis: int = 0

    # Combat modifiers
    attack_speed: float = 1.0           # Attacks per turn
    crit_chance: float = 0.0            # Chance as ratio; can exceed 1.0 for higher tiers
    crit_damage: float = 2.0            # 1.5 => 150% damage on crit
    status_chance: float = 1.0          # Multiplier on status application chance

    def normalized_crit(self) -> Tuple[float, float]:
        """
        Return crit chance and crit damage without overflow conversion.
        Crit tiers (when chance > 100%) are handled in combat logic.
        """
        return max(self.crit_chance, 0.0), self.crit_damage

    # ------------------------------------------------------------------
    # Status application helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _effective_resistance(res: int) -> float:
        """Avoid division by zero: treat 0 as 1 for formulas."""
        return float(res if res > 0 else 1)

    @staticmethod
    def calc_application(damage: int, resistance: int, combo_factor: float = 1.0,
                         status_mult: float = 1.0) -> Dict[str, float]:
        """
        Compute stack application chance for an effect.
        Formula: raw = (damage * status_mult) / (resistance * 2 * combo_factor)
        - guaranteed_stacks = floor(raw)
        - extra_chance = raw - floor(raw) (capped 0-1) to add +1 stack
        Example from prompt: toxic uses combo_factor=2 (extra *2 in demo).
        """
        eff_res = WeaponStats._effective_resistance(resistance)
        raw = (damage * status_mult) / (eff_res * 2.0 * combo_factor)
        guaranteed = int(raw)
        extra_chance = max(0.0, min(raw - guaranteed, 1.0))
        return {
            "raw": raw,
            "guaranteed_stacks": guaranteed,
            "extra_stack_chance": extra_chance,
            "at_least_one": min(raw, 1.0)
        }

    # ------------------------------------------------------------------
    # Per-effect calculations
    # ------------------------------------------------------------------
    @staticmethod
    def slash_dot_per_turn(dmg: int, res: int, stacks: int) -> float:
        ratio = dmg / WeaponStats._effective_resistance(res)
        return ratio * dmg * (min(stacks, 10) * 0.20)

    @staticmethod
    def impact_stun_chance(stacks: int) -> float:
        return min(stacks, 10) * 0.03

    @staticmethod
    def pierce_armor_shred_chance(stacks: int) -> float:
        return min(stacks, 10) * 0.10

    @staticmethod
    def fire_dot_per_turn(dmg: int, res: int, stacks: int) -> Tuple[float, float]:
        ratio = dmg / WeaponStats._effective_resistance(res)
        per_turn = ratio * dmg * (min(stacks, 10) * 0.075)
        atk_down = min(stacks, 10) * 0.05
        return per_turn, atk_down

    @staticmethod
    def poison_dot_per_turn(dmg: int, res: int, stacks: int) -> float:
        ratio = dmg / WeaponStats._effective_resistance(res)
        return ratio * dmg * (min(stacks, 10) * 0.05)

    @staticmethod
    def electric_dot_per_turn(dmg: int, res: int, turn: int, stacks: int) -> Tuple[float, float]:
        ratio = dmg / WeaponStats._effective_resistance(res)
        turn_mult = min(turn * 0.05, 3.0)  # 5% per turn, capped at 300%
        per_turn = ratio * dmg * turn_mult
        bonus_stun = min(stacks, 10) * 0.02
        return per_turn, bonus_stun

    @staticmethod
    def frost_slow_and_crit_vuln(stacks: int) -> Tuple[float, float]:
        slow = min(stacks, 10) * 0.09
        crit_vuln = min(stacks, 10) * 0.20
        return slow, crit_vuln

    # Combo effects
    @staticmethod
    def toxic_dot_per_turn(fire_dmg: int, poison_dmg: int, res: int, stacks: int) -> Tuple[float, float, bool]:
        total = fire_dmg + poison_dmg
        ratio = total / (WeaponStats._effective_resistance(res) * 2.0)
        per_turn = ratio * total * (min(stacks, 10) * 0.10)
        atk_down = min(stacks, 10) * 0.05
        bypass_shield = True
        return per_turn, atk_down, bypass_shield

    @staticmethod
    def radiation_dot_and_confuse(fire_dmg: int, electric_dmg: int, res: int, turn: int, stacks: int) -> Tuple[float, float, float]:
        total = fire_dmg + electric_dmg
        ratio = total / WeaponStats._effective_resistance(res)
        turn_mult = min(turn * 0.05, 3.0)
        per_turn = ratio * total * turn_mult
        confuse_chance = min(stacks, 10) * 0.10
        reflected_ratio = 0.80  # victim takes % of their own damage
        return per_turn, confuse_chance, reflected_ratio

    @staticmethod
    def blast_explosion(fire_dmg: int, frost_dmg: int, res: int, stacks: int) -> float:
        total = fire_dmg + frost_dmg
        ratio = total / WeaponStats._effective_resistance(res)
        return ratio * total * (min(stacks, 10) * 0.40)

    @staticmethod
    def corrosive_dot_and_def_down(poison_dmg: int, electric_dmg: int, res: int, stacks: int) -> Tuple[float, float]:
        total = poison_dmg + electric_dmg
        ratio = total / (WeaponStats._effective_resistance(res) * 2.0)
        per_turn = ratio * total * (min(stacks, 10) * 0.10)
        def_down = min(stacks, 10) * 0.10
        return per_turn, def_down

    @staticmethod
    def frostbite_triggers(poison_dmg: int, frost_dmg: int, res: int, stacks: int) -> Dict[int, Dict[str, float]]:
        """Return explosion data for key stack thresholds 4, 7, 10."""
        total = poison_dmg + frost_dmg
        ratio = total / (WeaponStats._effective_resistance(res) * 2.0)
        result: Dict[int, Dict[str, float]] = {}
        thresholds = {4: 2.0, 7: 4.0, 10: 6.0}
        for threshold, mult in thresholds.items():
            if stacks >= threshold:
                result[threshold] = {
                    "damage": ratio * total * mult,
                    "def_down": 0.25 if threshold == 7 else 0.0,
                    "atk_down": 0.25 if threshold == 10 else 0.0,
                    "duration_turns": 5 if threshold in (7, 10) else 0
                }
        return result

    @staticmethod
    def paralysis_dot_and_stun(electric_dmg: int, frost_dmg: int, res: int, turn: int, stacks: int) -> Tuple[float, float]:
        total = electric_dmg + frost_dmg
        ratio = total / WeaponStats._effective_resistance(res)
        turn_mult = min(turn * 0.05, 3.0)
        per_turn = ratio * total * turn_mult
        bonus_stun = min(stacks, 10) * 0.02 + 0.50  # flat +50%
        return per_turn, bonus_stun

    # ------------------------------------------------------------------
    # Convenience summary
    # ------------------------------------------------------------------
    def build_application_report(self, resist: ResistanceProfile, turn: int = 1) -> Dict[str, Dict]:
        """Compute application chances and effect magnitudes for one hit."""
        status_mult = self.status_chance
        report: Dict[str, Dict] = {}

        # Physical
        if self.slash:
            info = self.calc_application(self.slash, resist.get(PhysicalEffect.SLASH), status_mult=status_mult)
            report["slash"] = info
        if self.impact:
            info = self.calc_application(self.impact, resist.get(PhysicalEffect.IMPACT), status_mult=status_mult)
            info["stun_chance_per_stack"] = self.impact_stun_chance(1)
            report["impact"] = info
        if self.pierce:
            info = self.calc_application(self.pierce, resist.get(PhysicalEffect.PIERCE), status_mult=status_mult)
            info["armor_shred_per_stack"] = self.pierce_armor_shred_chance(1)
            report["pierce"] = info

        # Elemental
        if self.fire:
            info = self.calc_application(self.fire, resist.get(ElementalEffect.FIRE), status_mult=status_mult)
            report["fire"] = info
        if self.poison:
            info = self.calc_application(self.poison, resist.get(ElementalEffect.POISON), status_mult=status_mult)
            report["poison"] = info
        if self.electric:
            info = self.calc_application(self.electric, resist.get(ElementalEffect.ELECTRIC), status_mult=status_mult)
            report["electric"] = info
        if self.frost:
            info = self.calc_application(self.frost, resist.get(ElementalEffect.FROST), status_mult=status_mult)
            report["frost"] = info

        # Combo (use combo_factor=2 per prompt example for two-element mixes)
        if self.toxic:
            info = self.calc_application(self.toxic, resist.get(ComboEffect.TOXIC), combo_factor=2.0, status_mult=status_mult)
            report["toxic"] = info
        if self.radiation:
            info = self.calc_application(self.radiation, resist.get(ComboEffect.RADIATION), combo_factor=2.0, status_mult=status_mult)
            report["radiation"] = info
        if self.blast:
            info = self.calc_application(self.blast, resist.get(ComboEffect.BLAST), combo_factor=2.0, status_mult=status_mult)
            report["blast"] = info
        if self.corrosive:
            info = self.calc_application(self.corrosive, resist.get(ComboEffect.CORROSIVE), combo_factor=2.0, status_mult=status_mult)
            report["corrosive"] = info
        if self.frostbite:
            info = self.calc_application(self.frostbite, resist.get(ComboEffect.FROSTBITE), combo_factor=2.0, status_mult=status_mult)
            report["frostbite"] = info
        if self.paralysis:
            info = self.calc_application(self.paralysis, resist.get(ComboEffect.PARALYSIS), combo_factor=2.0, status_mult=status_mult)
            report["paralysis"] = info

        # Crit (no overflow conversion; tiers handled in combat)
        report["crit"] = {
            "crit_chance": max(self.crit_chance, 0.0),
            "crit_damage": self.crit_damage
        }

        # Attack speed
        report["attack_speed"] = {"attacks_per_turn": self.attack_speed}

        return report


# ---------------------------------------------------------------------------
# Example usage
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    weapon = WeaponStats(
        attack=100,
        slash=80,
        impact=10,
        pierce=10,
        electric=40,
        toxic=400,
        attack_speed=1.2,
        crit_chance=1.10,   # 110% means 100% Tier1 and 10% chance to reach Tier2 (handled in combat)
        crit_damage=1.8,
        status_chance=1.0,
    )

    target_res = ResistanceProfile(
        slash=70,
        electric=70,
        toxic=70,
    )

    report = weapon.build_application_report(target_res)
    print("Application summary (per hit):")
    for k, v in report.items():
        print(f"- {k}: {v}")

    # Slash DoT preview with 3 stacks vs res 70
    slash_dot = WeaponStats.slash_dot_per_turn(weapon.slash, target_res.slash, stacks=3)
    print(f"\nSlash DoT per turn (3 stacks): {slash_dot:.2f}")
