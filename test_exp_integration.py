"""
Integration Test: Character gains exp from monsters and levels up
"""

from stats import CharacterStats
from character_progression import CharacterProgression
from classes import CharacterClassState, CharacterClass, level_up_with_class
from currencies import earn_from_monster
import random

print("=" * 70)
print("EXP INTEGRATION TEST: MONSTER KILLS → LEVEL UP")
print("=" * 70)

rng = random.Random(42)

# Create character
char = CharacterStats()
prog = CharacterProgression(level=1)
char.progression = prog
char.char_class = CharacterClassState()

print(f"\nStarting character:")
print(f"  Level: {prog.level}")
print(f"  Exp: {prog.current_exp}/{prog.exp_needed}")
print(f"  Class: {char.char_class.current.value}")
print(f"  Gold: {char.wallet.gold}")

# Kill some monsters
print("\n" + "=" * 70)
print("Killing monsters and gaining exp...")
print("=" * 70)

monsters_killed = 0
for difficulty in ["easy", "easy", "normal", "easy", "normal", "hard"]:
    # Earn gold and exp
    reward = earn_from_monster(char.wallet, difficulty, rng)
    
    # Gain exp
    exp_result = prog.gain_exp(reward['exp'])
    monsters_killed += 1
    
    print(f"\nMonster #{monsters_killed} ({difficulty}):")
    print(f"  Rewards: {reward['gold']} gold, {reward['exp']} exp")
    print(f"  Leveled up: {exp_result['leveled_up']}")
    
    if exp_result['leveled_up']:
        for lvl_up in exp_result['level_ups']:
            print(f"    → LEVEL UP! Now Lv{lvl_up['level']}")
            # Apply class bonuses if any
            if char.char_class:
                bonus = char.char_class.apply_level_bonus(prog)
                if bonus.get('bonuses'):
                    print(f"       Class bonuses: {bonus['bonuses']}")
    
    print(f"  Current: Lv{prog.level}, {prog.current_exp}/{prog.exp_needed} exp")

print("\n" + "=" * 70)
print("FINAL CHARACTER STATUS")
print("=" * 70)
print(f"Level: {prog.level}")
print(f"Exp: {prog.current_exp}/{prog.exp_needed}")
print(f"Gold: {char.wallet.gold}")
print(f"Monsters killed: {monsters_killed}")
print(f"Total allocation points: {prog.total_points_available}")

# Test class change scenario
print("\n" + "=" * 70)
print("Simulate reaching Lv5 and changing class")
print("=" * 70)

# Level to 5 if not already
while prog.level < 5:
    prog.gain_exp(50)
    if prog.level >= 5:
        break

print(f"Current level: {prog.level}")

# Add funds and change to Trainee Warrior
char.wallet.add_gold(1000)
char.wallet.add_magic_stone(10)

change_result = char.char_class.change_class(
    char, prog, CharacterClass.TRAINEE_WARRIOR, 
    "Trung tâm chuyển nghề"
)
print(f"Class change: {change_result.ok} - {change_result.message}")
print(f"New class: {char.char_class.current.value}")

# Level up once more with class bonuses
print(f"\nGaining exp with new class...")
print(f"  Before: Lv{prog.level}, {prog.current_exp}/{prog.exp_needed} exp")

exp_to_give = prog.exp_needed - prog.current_exp + 50  # Enough to level + overflow
exp_res = prog.gain_exp(exp_to_give)

print(f"  Gained: {exp_to_give} exp")
print(f"  Leveled up: {exp_res['leveled_up']}")

if exp_res['leveled_up']:
    # Apply class bonuses for each level gained
    for i, lvl_data in enumerate(exp_res['level_ups']):
        bonus = char.char_class.apply_level_bonus(prog)
        print(f"  Level up #{i+1}! Now Lv{lvl_data['level']}")
        print(f"    Trainee Warrior bonuses: +{bonus['bonuses']['vigor']} vigor, +{bonus['bonuses']['endurance']} end, +{bonus['bonuses']['primary']['delta']} {bonus['bonuses']['primary']['stat']}")
    
    print(f"\n  Final stats:")
    print(f"    Vigor: {prog.vigor}, Endurance: {prog.endurance}, Strength: {prog.strength}")
    print(f"    Exp: {prog.current_exp}/{prog.exp_needed}")
else:
    print(f"  No level up occurred")

print("\n✅ Integration test completed!")
