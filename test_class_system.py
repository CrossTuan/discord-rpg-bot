"""
Test Class System: leveling bonuses and class changes with costs and requirements.
"""

from stats import CharacterStats
from character_progression import CharacterProgression
from classes import CharacterClassState, CharacterClass, level_up_with_class

print("=" * 70)
print("CLASS SYSTEM TESTS")
print("=" * 70)

# Create character
char = CharacterStats()
prog = CharacterProgression(level=1)
char.progression = prog
char.char_class = CharacterClassState()

# Level to 5
print("\nLeveling to 5 (Unemployed)...")
for _ in range(4):
    level_up_with_class(prog, char.char_class)
print(f"Level: {prog.level}, Points: {prog.total_points_available}")

# Fund wallet for tier2
char.wallet.add_gold(1000)
char.wallet.add_magic_stone(10)

# Change to Trainee Mage at center
print("Changing to Trainee Mage...")
res = char.char_class.change_class(char, prog, CharacterClass.TRAINEE_MAGE, "Trung tâm chuyển nghề")
print(res.ok, res.message)

# Level 5→10 and check per-level +1 vigor/endurance/intelligence
print("\nLeveling 5→10 with Trainee bonuses...")
base_vig = prog.vigor
base_end = prog.endurance
base_int = prog.intelligence
for _ in range(5):
    level_up_with_class(prog, char.char_class)
print(f"Vigor: {base_vig}→{prog.vigor} (+{prog.vigor-base_vig})")
print(f"Endurance: {base_end}→{prog.endurance} (+{prog.endurance-base_end})")
print(f"Intelligence: {base_int}→{prog.intelligence} (+{prog.intelligence-base_int})")

# Level to 25
print("\nLeveling to 25...")
while prog.level < 25:
    level_up_with_class(prog, char.char_class)
print(f"Level: {prog.level}")

# Fund wallet for tier3 and change with challenge
char.wallet.add_gold(5000)
char.wallet.add_magic_stone(50)
print("Changing to Novice Mage (challenge passed)...")
res2 = char.char_class.change_class(char, prog, CharacterClass.NOVICE_MAGE, "Trung tâm chuyển nghề", challenge_passed=True)
print(res2.ok, res2.message)

# Level once at Tier3 and check +2 bonuses
print("\nLeveling once at Tier3...")
base_vig2 = prog.vigor
base_end2 = prog.endurance
base_int2 = prog.intelligence
level_up_with_class(prog, char.char_class)
print(f"Vigor: {base_vig2}→{prog.vigor} (+{prog.vigor-base_vig2})")
print(f"Endurance: {base_end2}→{prog.endurance} (+{prog.endurance-base_end2})")
print(f"Intelligence: {base_int2}→{prog.intelligence} (+{prog.intelligence-base_int2})")

print("\n✅ Class system tests completed!")
