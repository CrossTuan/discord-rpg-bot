"""
Test Integration: Character + Progression + Race + Equipment
Kiểm tra tích hợp đầy đủ các hệ thống
"""

from stats import CharacterStats
from character_progression import CharacterProgression
from races_factions import CharacterRace, RaceType
from equipment import Equipment, EquipmentType, Rarity
import random


print("=" * 70)
print("FULL INTEGRATION TEST: CHARACTER CREATION")
print("=" * 70)

# Tạo character với progression và race
print("\n📌 Creating Human character (The Alliance)...\n")

# 1. Tạo progression (level 10)
prog = CharacterProgression(level=1)
for _ in range(9):
    prog.level_up()

# Allocate stats
prog.allocate_stat("vigor", 15)
prog.allocate_stat("mind", 10)
prog.allocate_stat("endurance", 10)
prog.allocate_stat("strength", 10)
prog.allocate_stat("lucky", 5)

# 2. Tạo character stats
char = CharacterStats(hp=100, max_hp=100, mp=100, max_mp=100, defense=50)

# 3. Gán progression và race
char.progression = prog
char.race = CharacterRace(RaceType.HUMAN)

# 4. Áp dụng progression bonuses
print("Applying progression bonuses...")
prog_report = prog.apply_to_character_stats(char)
print(f"  HP: {char.hp}/{char.max_hp}")
print(f"  MP: {char.mp}/{char.max_mp}")
print(f"  DEF: {char.defense}")
print(f"  TS: {char.temporary_shield}")

# 5. Áp dụng racial bonuses
print("\nApplying racial bonuses...")
race_report = char.race.apply_static_bonuses(char)
print(f"  Race: {race_report['race']}")
for bonus in race_report['bonuses']:
    print(f"  - {bonus}")
print(f"  Drop Rate: {prog.drop_rate*100:.1f}%")

# 6. Trang bị equipment
print("\nEquipping gear...")
rng = random.Random(42)

chest = Equipment(
    equipment_type=EquipmentType.CHEST,
    rarity=Rarity.RARE,
    level=10,
    rng=rng
)
chest.generate_bonuses()
chest_report = chest.apply_to_character(char)

print(f"  {chest.name}")
print(f"  Final HP: {char.hp}/{char.max_hp}")
print(f"  Final DEF: {char.defense}")

print("\n" + "=" * 70)
print("CHARACTER SUMMARY")
print("=" * 70)
print(f"Race: {char.race.race.value} ({char.race.faction.value})")
print(f"Level: {prog.level}")
print(f"HP: {char.hp}/{char.max_hp}")
print(f"MP: {char.mp}/{char.max_mp}")
print(f"TS: {char.temporary_shield}")
print(f"DEF: {char.defense}")
print(f"Stamina: {prog.stamina}")
print(f"Drop Rate: +{prog.drop_rate*100:.1f}%")

# ================================================================
print("\n" + "=" * 70)
print("TEST 2: RACIAL PASSIVE IN COMBAT")
print("=" * 70)

# Test Orc Bloodrage
print("\n🩸 ORC BLOODRAGE SIMULATION:")
orc_char = CharacterStats(hp=1000, max_hp=1000, defense=100)
orc_char.race = CharacterRace(RaceType.ORC)

base_damage = 100
print(f"Base damage: {base_damage}")

for hp_pct in [100, 75, 50, 25]:
    orc_char.hp = int(orc_char.max_hp * (hp_pct / 100))
    mult = orc_char.race.get_damage_multiplier(orc_char)
    final_dmg = base_damage * mult
    print(f"  HP {hp_pct}%: Damage = {final_dmg:.0f} (x{mult:.2f})")

# Test Blood Elf conversion
print("\n🩸 BLOOD ELF MP→HP CONVERSION:")
blood_elf_char = CharacterStats(hp=500, max_hp=500, mp=300, max_mp=300)
blood_elf_char.race = CharacterRace(RaceType.BLOOD_ELF)

print(f"Before: HP {blood_elf_char.hp}/{blood_elf_char.max_hp}, MP {blood_elf_char.mp}/{blood_elf_char.max_mp}")
blood_elf_char.race.apply_static_bonuses(blood_elf_char)
print(f"After:  HP {blood_elf_char.hp}/{blood_elf_char.max_hp}, MP {blood_elf_char.mp}/{blood_elf_char.max_mp}")

# Test Troll regeneration
print("\n🧌 TROLL REGENERATION SIMULATION:")
troll_char = CharacterStats(hp=500, max_hp=1000)
troll_char.race = CharacterRace(RaceType.TROLL)

print(f"Turn 0: HP {troll_char.hp}/{troll_char.max_hp}")
for turn in range(1, 6):
    report = troll_char.race.process_turn_start(troll_char)
    print(f"Turn {turn}: HP {troll_char.hp}/{troll_char.max_hp} ({report['effects'][0]})")

# Test Skeleton damage reduction
print("\n💀 SKELETON DAMAGE REDUCTION:")
skeleton_char = CharacterStats(hp=1000, max_hp=1000)
skeleton_char.race = CharacterRace(RaceType.SKELETON)

incoming_damage = 200
mult = skeleton_char.race.get_incoming_damage_multiplier(skeleton_char)
final_dmg = incoming_damage * mult
print(f"Incoming damage: {incoming_damage}")
print(f"After reduction: {final_dmg:.0f} (-{(1-mult)*100:.0f}%)")

# Slash DoT immunity
slash_dot = 50
modified_dot = skeleton_char.race.modify_slash_dot(slash_dot)
print(f"Slash DoT: {slash_dot} → {modified_dot:.0f} (immune)")

# Test Undead resistance
print("\n🧟 UNDEAD RESISTANCE BONUS:")
undead_char = CharacterStats()
undead_char.race = CharacterRace(RaceType.UNDEAD)

print(f"Before: Slash Res = {undead_char.resistance_slash}")
undead_char.race.apply_static_bonuses(undead_char)
print(f"After:  Slash Res = {undead_char.resistance_slash}")
print(f"        Fire Res = {undead_char.resistance_fire}")
print(f"        All Res = +100")

# Test Beastman fury
print("\n🐺 BEASTMAN PRIMAL FURY PROGRESSION:")
beast_char = CharacterStats()
beast_char.race = CharacterRace(RaceType.BEASTMAN)

base_damage = 100
print(f"Base damage: {base_damage}")

for turn in range(6):
    mult = beast_char.race.get_damage_multiplier(beast_char)
    final_dmg = base_damage * mult
    report = beast_char.race.process_turn_start(beast_char)
    print(f"Turn {turn}: Damage = {final_dmg:.0f} (x{mult:.2f})")

# Test Lizardman scaled armor
print("\n🦎 LIZARDMAN SCALED ARMOR:")
lizard_char = CharacterStats(hp=1000, max_hp=1000, defense=100)
lizard_char.race = CharacterRace(RaceType.LIZARDMAN)

print(f"Base DEF: {lizard_char.defense}")

for hp_pct in [100, 75, 50, 26, 25]:
    lizard_char.hp = int(lizard_char.max_hp * (hp_pct / 100))
    mult = lizard_char.race.get_defense_multiplier(lizard_char)
    effective_def = lizard_char.defense * mult
    print(f"  HP {hp_pct:>3}%: Effective DEF = {effective_def:.0f} (x{mult:.2f})")

# Test Elf mana shield
print("\n🧝 ELF MANA SHIELD:")
elf_char = CharacterStats(hp=500, max_hp=500, mp=300, max_mp=300, temporary_shield=0)
elf_char.race = CharacterRace(RaceType.ELF)

print(f"Before turn: TS = {elf_char.temporary_shield}, MP = {elf_char.max_mp}")
report = elf_char.race.process_turn_start(elf_char)
print(f"After turn:  TS = {elf_char.temporary_shield} ({report['effects'][0]})")

# Test Ghoul toxic bite
print("\n🧟 GHOUL TOXIC BITE:")
ghoul_char = CharacterStats()
ghoul_char.race = CharacterRace(RaceType.GHOUL)

# Case 1: No toxic weapon
chance, bypass = ghoul_char.race.calculate_ghoul_toxic_chance(0.0, False)
print(f"No toxic weapon:")
print(f"  Chance: {chance*100:.0f}% (bypass resistance: {bypass})")

# Case 2: Weapon with 5% toxic
chance, bypass = ghoul_char.race.calculate_ghoul_toxic_chance(0.05, True)
print(f"Weapon has 5% toxic:")
print(f"  Chance: {chance*100:.0f}% (5% + 50% = {chance*100:.0f}%, bypass: {bypass})")

# Case 3: Weapon with 35% toxic
chance, bypass = ghoul_char.race.calculate_ghoul_toxic_chance(0.35, True)
print(f"Weapon has 35% toxic:")
print(f"  Chance: {chance*100:.0f}% (35% + 50% = {chance*100:.0f}%, bypass: {bypass})")

# Test Fishman stun bonus
print("\n🐟 FISHMAN STUN BONUS:")
fishman_char = CharacterStats()
fishman_char.race = CharacterRace(RaceType.FISHMAN)

base_stun = 0.15  # 15% base stun
bonus = fishman_char.race.get_stun_bonus()
total_stun = base_stun + bonus
print(f"Base stun chance: {base_stun*100:.0f}%")
print(f"Racial bonus: +{bonus*100:.0f}%")
print(f"Total stun chance: {total_stun*100:.0f}%")

# Test Dwarf stamina
print("\n⚒️  DWARF STAMINA BONUS:")
dwarf_char = CharacterStats()
dwarf_prog = CharacterProgression(level=1)
[dwarf_prog.level_up() for _ in range(9)]
dwarf_prog.allocate_stat("endurance", 20)  # 20 endurance = 40 stamina
dwarf_char.progression = dwarf_prog
dwarf_char.race = CharacterRace(RaceType.DWARF)

print(f"Endurance: {dwarf_prog.endurance}")
print(f"Base stamina: {dwarf_prog.stamina}")
dwarf_char.race.apply_static_bonuses(dwarf_char)
print(f"After racial: {dwarf_prog.stamina} (x2)")

print("\n✅ All integration tests completed!")
