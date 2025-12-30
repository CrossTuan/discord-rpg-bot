"""
Test Currency System: wallet operations, earning, loot, salvage, class change payment
"""

from currencies import (
    CurrencyWallet,
    earn_from_monster,
    earn_from_event,
    loot_from_chest,
    salvage_equipment,
    can_pay_class_change,
    pay_class_change,
)
from equipment import Equipment, EquipmentType, Rarity
import random

print("=" * 70)
print("CURRENCY SYSTEM TESTS")
print("=" * 70)

rng = random.Random(123)
wallet = CurrencyWallet()

print("Initial:", wallet.info())

# Earn from monsters
for diff in ["easy", "normal", "hard", "boss"]:
    res = earn_from_monster(wallet, diff, rng)
    print(f"Monster ({diff}): +{res['gold']} gold → {res['wallet']}")

# Event rewards
res = earn_from_event(wallet, tier=4, rng=rng)
print(f"Event tier 4: +{res['gold']} gold, +{res['magic_stone']} stones → {res['wallet']}")

# Chest loot
chest = Equipment(equipment_type=EquipmentType.CHEST, rarity=Rarity.EPIC, level=35, rng=rng)
chest.generate_bonuses()
res = loot_from_chest(wallet, chest, rng)
print(f"Chest loot: +{res['gold']} gold → {res['wallet']}")

# Salvage equipment
res = salvage_equipment(wallet, chest, rng)
print(f"Salvage: +{res['magic_stone']} stones → {res['wallet']}")

# Spend for class change
print("\nClass change payments:")
print("  Can pay tier2?", can_pay_class_change(wallet, "tier2"))
print("  Paying tier2:")
print("   ", pay_class_change(wallet, "tier2"))
print("  After tier2:", wallet.info())

print("  Can pay tier3?", can_pay_class_change(wallet, "tier3"))
print("  Paying tier3:")
print("   ", pay_class_change(wallet, "tier3"))
print("  After tier3:", wallet.info())

print("\n✅ Currency tests completed!")
