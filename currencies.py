"""
Currency System for Discord RPG Bot
- Two currencies: Gold, Magic Stone
- Wallet management: earn, spend, check affordability
- Sources: monsters, quests, events, chests
- Conversions: salvage equipment to magic stones
"""

from dataclasses import dataclass, field
from typing import Dict, Optional
import random

from equipment import Equipment, Rarity


# ---------------------------------------------------------------------------
# Wallet
# ---------------------------------------------------------------------------
@dataclass
class CurrencyWallet:
    """Simple wallet holding Gold and Magic Stones."""
    gold: int = 0
    magic_stone: int = 0

    def info(self) -> str:
        return f"Gold: {self.gold}, Magic Stone: {self.magic_stone}"

    # Deposits
    def add_gold(self, amount: int) -> int:
        self.gold += max(0, int(amount))
        return self.gold

    def add_magic_stone(self, amount: int) -> int:
        self.magic_stone += max(0, int(amount))
        return self.magic_stone

    # Withdrawals
    def spend_gold(self, amount: int) -> bool:
        amount = int(amount)
        if amount < 0:
            return False
        if self.gold >= amount:
            self.gold -= amount
            return True
        return False

    def spend_magic_stone(self, amount: int) -> bool:
        amount = int(amount)
        if amount < 0:
            return False
        if self.magic_stone >= amount:
            self.magic_stone -= amount
            return True
        return False

    def can_afford(self, gold_cost: int = 0, stone_cost: int = 0) -> bool:
        return self.gold >= int(gold_cost) and self.magic_stone >= int(stone_cost)

    def spend(self, gold_cost: int = 0, stone_cost: int = 0) -> Dict:
        if not self.can_afford(gold_cost, stone_cost):
            return {"ok": False, "error": "Insufficient funds", "wallet": self.info()}
        self.gold -= int(gold_cost)
        self.magic_stone -= int(stone_cost)
        return {"ok": True, "spent": {"gold": int(gold_cost), "magic_stone": int(stone_cost)}, "wallet": self.info()}


# ---------------------------------------------------------------------------
# Earning helpers
# ---------------------------------------------------------------------------

def earn_from_monster(wallet: CurrencyWallet, difficulty: str, rng: Optional[random.Random] = None) -> Dict:
    """
    Earn gold and exp from monsters. Difficulty tiers affect rewards.
    difficulty: 'easy' | 'normal' | 'hard' | 'boss'
    Returns: {'source': 'monster', 'difficulty': str, 'gold': int, 'exp': int, 'wallet': str}
    """
    rng = rng or random.Random()
    gold_map = {
        "easy": (5, 15),
        "normal": (15, 40),
        "hard": (40, 100),
        "boss": (200, 400),
    }
    exp_map = {
        "easy": (10, 25),
        "normal": (25, 60),
        "hard": (60, 150),
        "boss": (300, 600),
    }
    
    gold_lo, gold_hi = gold_map.get(difficulty, (10, 20))
    exp_lo, exp_hi = exp_map.get(difficulty, (15, 30))
    
    gold = rng.randint(gold_lo, gold_hi)
    exp = rng.randint(exp_lo, exp_hi)
    
    wallet.add_gold(gold)
    return {"source": "monster", "difficulty": difficulty, "gold": gold, "exp": exp, "wallet": wallet.info()}


def earn_from_event(wallet: CurrencyWallet, tier: int, rng: Optional[random.Random] = None) -> Dict:
    """Events reward mixed currencies by event tier (1-5)."""
    rng = rng or random.Random()
    gold = rng.randint(20 * tier, 50 * tier)
    stones = rng.randint(1 * max(1, tier - 2), 3 * max(1, tier - 2)) if tier >= 3 else 0
    wallet.add_gold(gold)
    if stones:
        wallet.add_magic_stone(stones)
    return {"source": "event", "tier": tier, "gold": gold, "magic_stone": stones, "wallet": wallet.info()}


def loot_from_chest(wallet: CurrencyWallet, chest: Equipment, rng: Optional[random.Random] = None) -> Dict:
    """Loot gold from equipment chest by its level and rarity."""
    rng = rng or random.Random()
    rarity_factor = {
        Rarity.COMMON: 1.0,
        Rarity.UNCOMMON: 1.2,
        Rarity.RARE: 1.6,
        Rarity.EPIC: 2.2,
        Rarity.LEGENDARY: 3.5,
        Rarity.UNIQUE: 4.0,
    }[chest.rarity]
    base = int(chest.level * 10 * rarity_factor)
    variance = rng.randint(int(base * 0.1), int(base * 0.3))
    gold = base + variance
    wallet.add_gold(gold)
    return {"source": "chest", "equipment": chest.name, "gold": gold, "wallet": wallet.info()}


# ---------------------------------------------------------------------------
# Salvage equipment to magic stones
# ---------------------------------------------------------------------------

def salvage_equipment(wallet: CurrencyWallet, equip: Equipment, rng: Optional[random.Random] = None) -> Dict:
    """
    Disassemble equipment into magic stones.
    Formula (simple, level-based): stones = floor(level * rarity_coef) + random small bonus.
    """
    rng = rng or random.Random()
    rarity_coef = {
        Rarity.COMMON: 0.01,
        Rarity.UNCOMMON: 0.02,
        Rarity.RARE: 0.05,
        Rarity.EPIC: 0.08,
        Rarity.LEGENDARY: 0.12,
        Rarity.UNIQUE: 0.15,
    }[equip.rarity]
    base = int(equip.level * rarity_coef)
    bonus = rng.randint(0, max(0, base))
    stones = base + bonus
    wallet.add_magic_stone(stones)
    return {"action": "salvage", "equipment": equip.name, "magic_stone": stones, "wallet": wallet.info()}


# ---------------------------------------------------------------------------
# Class change costs (for integration with class system later)
# ---------------------------------------------------------------------------
@dataclass
class ClassChangeCost:
    gold: int
    magic_stone: int


DEFAULT_CLASS_CHANGE_COSTS = {
    # Tier 1 → Tier 2 (at level >= 5)
    "tier2": ClassChangeCost(gold=500, magic_stone=5),
    # Tier 2 → Tier 3 (at level >= 25)
    "tier3": ClassChangeCost(gold=2500, magic_stone=20),
}


def can_pay_class_change(wallet: CurrencyWallet, target_tier: str) -> bool:
    cost = DEFAULT_CLASS_CHANGE_COSTS.get(target_tier)
    if not cost:
        return False
    return wallet.can_afford(cost.gold, cost.magic_stone)


def pay_class_change(wallet: CurrencyWallet, target_tier: str) -> Dict:
    cost = DEFAULT_CLASS_CHANGE_COSTS.get(target_tier)
    if not cost:
        return {"ok": False, "error": "Unknown target tier"}
    return wallet.spend(cost.gold, cost.magic_stone)


# ---------------------------------------------------------------------------
# Simple demo
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    rng = random.Random(42)
    from equipment import Equipment, EquipmentType

    wallet = CurrencyWallet()
    print("Initial:", wallet.info())

    earn_from_monster(wallet, "easy", rng)
    earn_from_monster(wallet, "boss", rng)
    print("After monsters:", wallet.info())

    chest = Equipment(equipment_type=EquipmentType.CHEST, rarity=Rarity.RARE, level=20, rng=rng)
    chest.generate_bonuses()
    loot_from_chest(wallet, chest, rng)
    print("After chest:", wallet.info())

    res = salvage_equipment(wallet, chest, rng)
    print("Salvaged:", res)

    print("Can pay tier2:", can_pay_class_change(wallet, "tier2"))
    print("Pay tier2:", pay_class_change(wallet, "tier2"))
    print("Final:", wallet.info())
