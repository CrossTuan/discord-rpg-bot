"""
Class System (Chức Nghiệp)
- Tiers:
  Tier 1 (Lv1-5): Unemployed (Thất nghiệp)
  Tier 2 (Lv5-25): Trainee classes (Võ sĩ tập sự, Kẻ trộm tập sự, Pháp sư tập sự, Tu sĩ tập sự)
  Tier 3 (Lv25-75): Novice classes (Võ sĩ sơ cấp, Kẻ trộm sơ cấp, Pháp sư sơ cấp, Tu sĩ sơ cấp)

- Level Up Bonuses:
  All tiers: +5 allocation points per level (handled by CharacterProgression.level_up)
  Tier 2 per level: +1 vigor +1 endurance +1 primary stat
  Tier 3 per level: +2 vigor +2 endurance +2 primary stat

- Class Change Rules:
  Lv >= 5: Tier1 → Tier2 at 'Trung tâm chuyển nghề' (Starting Town), pay Tier2 cost
  Lv >= 25: Tier2 → Tier3 (matching track) at 'Trung tâm chuyển nghề' (Town 3), pay Tier3 cost + pass challenge
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple
import random

from currencies import can_pay_class_change, pay_class_change


class ClassTier(Enum):
    TIER1 = 1  # Lv1-5
    TIER2 = 2  # Lv5-25
    TIER3 = 3  # Lv25-75

    @staticmethod
    def level_range(tier: 'ClassTier') -> Tuple[int, int]:
        return {
            ClassTier.TIER1: (1, 5),
            ClassTier.TIER2: (5, 25),
            ClassTier.TIER3: (25, 75),
        }[tier]


class CharacterClass(Enum):
    # Tier 1
    UNEMPLOYED = "Thất nghiệp"
    # Tier 2
    TRAINEE_WARRIOR = "Võ sĩ tập sự"
    TRAINEE_THIEF = "Kẻ trộm tập sự"
    TRAINEE_MAGE = "Pháp sư tập sự"
    TRAINEE_CLERIC = "Tu sĩ tập sự"
    # Tier 3
    NOVICE_WARRIOR = "Võ sĩ sơ cấp"
    NOVICE_THIEF = "Kẻ trộm sơ cấp"
    NOVICE_MAGE = "Pháp sư sơ cấp"
    NOVICE_CLERIC = "Tu sĩ sơ cấp"

    @staticmethod
    def tier_of(cls: 'CharacterClass') -> ClassTier:
        if cls == CharacterClass.UNEMPLOYED:
            return ClassTier.TIER1
        if cls in (CharacterClass.TRAINEE_WARRIOR, CharacterClass.TRAINEE_THIEF,
                   CharacterClass.TRAINEE_MAGE, CharacterClass.TRAINEE_CLERIC):
            return ClassTier.TIER2
        return ClassTier.TIER3

    @staticmethod
    def primary_stat(cls: 'CharacterClass') -> Optional[str]:
        mapping = {
            CharacterClass.TRAINEE_WARRIOR: "strength",
            CharacterClass.NOVICE_WARRIOR: "strength",
            CharacterClass.TRAINEE_THIEF: "dexterity",
            CharacterClass.NOVICE_THIEF: "dexterity",
            CharacterClass.TRAINEE_MAGE: "intelligence",
            CharacterClass.NOVICE_MAGE: "intelligence",
            CharacterClass.TRAINEE_CLERIC: "faith",
            CharacterClass.NOVICE_CLERIC: "faith",
        }
        return mapping.get(cls)


@dataclass
class ClassChangeResult:
    ok: bool
    message: str
    spent: Optional[Dict] = None


@dataclass
class CharacterClassState:
    current: CharacterClass = CharacterClass.UNEMPLOYED
    history: list = field(default_factory=list)
    rng: random.Random = field(default_factory=random.Random)

    def apply_level_bonus(self, progression) -> Dict:
        """Apply per-level class bonuses to the progression (no point cost)."""
        tier = CharacterClass.tier_of(self.current)
        report = {"class": self.current.value, "bonuses": {}}
        
        # Tier 2: +1 vigor, +1 endurance, +1 primary
        # Tier 3: +2 vigor, +2 endurance, +2 primary
        if tier == ClassTier.TIER2:
            delta = 1
        elif tier == ClassTier.TIER3:
            delta = 2
        else:
            delta = 0
        
        if delta > 0:
            progression.vigor += delta
            progression.endurance += delta
            prim = CharacterClass.primary_stat(self.current)
            if prim:
                setattr(progression, prim, getattr(progression, prim) + delta)
            progression._update_derived_stats()
            report["bonuses"] = {
                "vigor": delta,
                "endurance": delta,
                "primary": {"stat": prim, "delta": delta}
            }
        
        return report

    def can_change_to(self, target: CharacterClass, progression, location: str, challenge_passed: bool = False) -> Tuple[bool, str, str]:
        """Validate class change conditions. Returns (ok, target_tier_key, reason)."""
        curr_tier = CharacterClass.tier_of(self.current)
        target_tier = CharacterClass.tier_of(target)
        
        # Validate track consistency at Tier3
        if target_tier == ClassTier.TIER3:
            valid_track = (
                (self.current == CharacterClass.TRAINEE_WARRIOR and target == CharacterClass.NOVICE_WARRIOR) or
                (self.current == CharacterClass.TRAINEE_THIEF and target == CharacterClass.NOVICE_THIEF) or
                (self.current == CharacterClass.TRAINEE_MAGE and target == CharacterClass.NOVICE_MAGE) or
                (self.current == CharacterClass.TRAINEE_CLERIC and target == CharacterClass.NOVICE_CLERIC)
            )
            if not valid_track:
                return (False, "", "Invalid track transition for Tier 3")
        
        # Location requirement (simplified string match)
        if "trung tâm chuyển nghề".lower() not in location.lower():
            return (False, "", "Must be at the Class Change Center")
        
        # Level thresholds
        if target_tier == ClassTier.TIER2:
            if progression.level < 5:
                return (False, "", "Level must be >= 5 for Tier 2")
            return (True, "tier2", "")
        elif target_tier == ClassTier.TIER3:
            if progression.level < 25:
                return (False, "", "Level must be >= 25 for Tier 3")
            if not challenge_passed:
                return (False, "", "Challenge not passed for Tier 3 change")
            return (True, "tier3", "")
        else:
            return (False, "", "Cannot change to Tier 1")

    def change_class(self, character, progression, target: CharacterClass, location: str, challenge_passed: bool = False) -> ClassChangeResult:
        """Perform class change if conditions and payment succeed."""
        ok, tier_key, reason = self.can_change_to(target, progression, location, challenge_passed)
        if not ok:
            return ClassChangeResult(False, reason)
        
        # Payment
        if not character.wallet:
            return ClassChangeResult(False, "No wallet attached to character")
        if not can_pay_class_change(character.wallet, tier_key):
            return ClassChangeResult(False, "Insufficient funds for class change")
        spent = pay_class_change(character.wallet, tier_key)
        if not spent.get("ok"):
            return ClassChangeResult(False, spent.get("error", "Payment failed"))
        
        # Apply change
        self.history.append(self.current)
        self.current = target
        return ClassChangeResult(True, f"Class changed to {target.value}", spent)


# ---------------------------------------------------------------------------
# Level up helper
# ---------------------------------------------------------------------------

def level_up_with_class(progression, class_state: CharacterClassState) -> Dict:
    """Level up progression and apply class bonuses in one call."""
    res = progression.level_up()
    bonus = class_state.apply_level_bonus(progression)
    return {"level_up": res, "class_bonus": bonus}


# ---------------------------------------------------------------------------
# Example
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    from stats import CharacterStats
    from character_progression import CharacterProgression

    char = CharacterStats()
    prog = CharacterProgression(level=1)
    char.progression = prog
    char.char_class = CharacterClassState()

    print("Lv up to 5 with UNEMPLOYED...")
    for _ in range(4):
        r = level_up_with_class(prog, char.char_class)
        pass
    print("Level:", prog.level, "points:", prog.total_points_available)

    # Prepare wallet funds
    char.wallet.add_gold(1000)
    char.wallet.add_magic_stone(10)

    print("Change to Trainee Warrior at center...")
    change = char.char_class.change_class(char, prog, CharacterClass.TRAINEE_WARRIOR, "Trung tâm chuyển nghề")
    print(change)

    print("Lv up to 7 and check bonuses...")
    for _ in range(2):
        level_up_with_class(prog, char.char_class)
    print("Vigor:", prog.vigor, "Endurance:", prog.endurance, "Strength:", prog.strength)

    print("Lv up to 25, then change to Novice Warrior with challenge...")
    while prog.level < 25:
        level_up_with_class(prog, char.char_class)
    char.wallet.add_gold(5000)
    char.wallet.add_magic_stone(50)
    change2 = char.char_class.change_class(char, prog, CharacterClass.NOVICE_WARRIOR, "Trung tâm chuyển nghề", challenge_passed=True)
    print(change2)

    print("Level up once at Tier 3 and check +2 bonuses...")
    level_up_with_class(prog, char.char_class)
    print("Vigor:", prog.vigor, "Endurance:", prog.endurance, "Strength:", prog.strength)
