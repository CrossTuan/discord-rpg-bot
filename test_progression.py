"""
Test Character Progression System
Kiểm tra level up, stat allocation, scaling calculations
"""

from character_progression import (
    CharacterProgression,
    ScalingGrade,
    WeaponScalingStats,
    calculate_weapon_attack_with_scaling
)
from stats import CharacterStats


print("=" * 70)
print("TEST 1: CHARACTER PROGRESSION - LEVEL UP & STAT ALLOCATION")
print("=" * 70)

# Tạo character mới
char = CharacterStats(hp=100, max_hp=100, mp=100, max_mp=100)
prog = CharacterProgression(level=1)

print(f"\n📊 Level 1: {prog}")
print(f"Points available: {prog.total_points_available}")

# Level up 10 lần
print("\n🔄 Leveling up 10 times...")
for i in range(10):
    result = prog.level_up()
    print(f"  Level {result['level']}: +{result['gained_points']} points (total: {result['total_available']})")

# Phân phối points
print("\n📍 Allocating points...")
stats_to_alloc = [
    ("vigor", 10),
    ("mind", 8),
    ("endurance", 8),
    ("lucky", 4),
    ("strength", 12),
    ("dexterity", 8),
]

for stat, amount in stats_to_alloc:
    result = prog.allocate_stat(stat, amount)
    if "error" not in result:
        print(f"  {stat}: +{result['added']} → {result['new_total']} (remaining: {result['points_remaining']})")
    else:
        print(f"  {stat}: ERROR - {result['error']}")

print(prog)

# Áp dụng vào character
print("\n✨ Applying progression to character stats...")
report = prog.apply_to_character_stats(char)
print(f"HP: {char.hp}/{char.max_hp}")
print(f"MP: {char.mp}/{char.max_mp}")
print(f"DEF: {char.defense}")
print(f"TS: {char.temporary_shield}")
print(f"Stamina: {prog.stamina}")
print(f"Drop Rate: +{prog.drop_rate*100:.1f}%")

print("\n✅ Progression bonuses applied:")
for key, value in report.items():
    if value:
        print(f"  {key}: {value}")

# ================================================================
print("\n" + "=" * 70)
print("TEST 2: WEAPON SCALING CALCULATION")
print("=" * 70)

print("\n🗡️  Example 1: Short Sword (base 100, 80 slash 10 impact 10 pierce)")
print("      Scaling: STR C (45%), DEX C (50%)")
print(f"      Character: STR {prog.strength}, DEX {prog.dexterity}\n")

base_attack_1 = {
    "slash": 80,
    "impact": 10,
    "pierce": 10
}

scaling_1 = WeaponScalingStats(
    strength_grade=ScalingGrade.C,
    dexterity_grade=ScalingGrade.C,
    intelligence_grade=None,
    faith_grade=None
)

result_1 = calculate_weapon_attack_with_scaling(base_attack_1, scaling_1, prog)

print(f"  Base Attack Total: {result_1['base_total']}")
print(f"  Scaling Bonuses:")
for stat, bonus in result_1['scaling_bonuses'].items():
    print(f"    - {stat}: +{bonus:.1f}")
print(f"  Total Scaling: +{result_1['scaling_total']:.1f}")
print(f"  Final Attack: {result_1['final_total']:.1f}")
print(f"  Damage Distribution:")
for dtype, dmg in result_1['damage_split'].items():
    print(f"    - {dtype}: {dmg:.1f}")

# ================================================================
print("\n" + "=" * 70)
print("TEST 3: WEAPON WITH RUNIC SCALING (Simulated)")
print("=" * 70)

# Tạo character khác với stats cao hơn
prog2 = CharacterProgression(level=1)
for _ in range(20):
    prog2.level_up()

# Level 21 có (21-1)*5 = 100 points
prog2.allocate_stat("strength", 100)
# Allocate remaining cho DEX từ level 22
prog2.level_up()  # Level 22: +5 more points
prog2.allocate_stat("dexterity", 5)

print(f"\n🗡️  Example 2: Weapon với stats cao")
print(f"    Character: STR {prog2.strength}, DEX {prog2.dexterity}, INT {prog2.intelligence}, FAI {prog2.faith}\n")

# Vũ khí base 100: 80 slash 10 impact 10 pierce
# Scaling: STR C (45%), DEX C (50%)
# Runic bonuses (thêm vào result):
#   - +90% Fire damage
#   - +90 Slash damage
#   - +50 Impact damage

base_attack_2 = {
    "slash": 80,
    "impact": 10,
    "pierce": 10,
}

scaling_2 = WeaponScalingStats(
    strength_grade=ScalingGrade.C,
    dexterity_grade=ScalingGrade.C,
)

result_2 = calculate_weapon_attack_with_scaling(base_attack_2, scaling_2, prog2)

print(f"Base Attack: {result_2['base_total']}")
print(f"Scaling Bonuses: {result_2['scaling_bonuses']}")
print(f"Base + Scaling: {result_2['final_total']:.1f}")

# Thêm runic bonuses
damage_after_scaling = result_2['damage_split'].copy()
print(f"\n⚙️  Applying Runes:")

# Rune 1: +90 Slash
rune1_slash = 90
damage_after_scaling["slash"] += rune1_slash
print(f"  Rune 1 (+90 Slash): +{rune1_slash}")
print(f"    → Slash: {damage_after_scaling['slash']:.1f}")

# Rune 2: +90% Fire (tính từ final attack total)
rune2_fire = result_2['final_total'] * 0.90
if "fire" not in damage_after_scaling:
    damage_after_scaling["fire"] = 0
damage_after_scaling["fire"] += rune2_fire
print(f"  Rune 2 (+90% Fire): +{rune2_fire:.1f}")
print(f"    → Fire: {damage_after_scaling['fire']:.1f}")

# Rune 3: +50 Impact
rune3_impact = 50
damage_after_scaling["impact"] += rune3_impact
print(f"  Rune 3 (+50 Impact): +{rune3_impact}")
print(f"    → Impact: {damage_after_scaling['impact']:.1f}")

total_final = sum(damage_after_scaling.values())
print(f"\n✅ Final Damage Breakdown:")
for dtype, dmg in sorted(damage_after_scaling.items()):
    print(f"  {dtype}: {dmg:.1f}")
print(f"TOTAL DAMAGE: {total_final:.1f}")

# ================================================================
print("\n" + "=" * 70)
print("TEST 4: SCALING GRADES REFERENCE")
print("=" * 70)

print("\nScaling Grade Reference:")
for grade in ScalingGrade:
    min_pct, max_pct = ScalingGrade.get_scaling_range(grade)
    print(f"  {grade.value}: {min_pct*100:.0f}%-{max_pct*100:.0f}%")

print("\nExample: 100 points in each grade")
test_stats = 100
for grade in ScalingGrade:
    bonus = CharacterProgression.get_scaling_bonus(test_stats, grade)
    print(f"  {grade.value} grade: +{bonus:.1f} (midpoint scaling)")

print("\n✅ All tests completed!")
