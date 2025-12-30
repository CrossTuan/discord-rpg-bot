"""
Test rune integration with combat system
- Per-turn HP/MP regen
- Per-turn shield generation (Blood Shield, Arcane Shield)
- Mana cost reduction (Efficiency)
- Skill damage bonus (Strength)
"""

from combat import Combatant, CombatStats, CombatState
from stats import CharacterStats
from skills import ALL_SKILLS
from runes import (
    RuneSystem, ItemRunes, build_core_rune, RuneType,
    apply_core_runes_to_character, EquipmentType
)
from currencies import CurrencyWallet


def test_per_turn_regen():
    """Test HP/MP restoration runes per turn"""
    print("="*70)
    print("TEST: PER-TURN HP/MP REGEN FROM RUNES")
    print("="*70)
    
    # Setup character with runes
    character = CharacterStats(hp=100, max_hp=100, mp=20, max_mp=30)
    system = RuneSystem()
    core_runes = ItemRunes(item_type=EquipmentType.CORE, item_level=10, system=system)
    
    # Attach Restoration (HP) and Absorb Mana (MP) runes
    restoration = build_core_rune(RuneType.RESTORATION, level=2)  # 3% HP per turn
    absorb_mana = build_core_rune(RuneType.ABSORB_MANA, level=1)  # 2% MP per turn
    core_runes.attach(restoration)
    core_runes.attach(absorb_mana)
    
    # Apply runes to character
    apply_core_runes_to_character(character, core_runes)
    
    print(f"Restoration rune: {restoration.percent()*100}% HP/turn")
    print(f"Absorb Mana rune: {absorb_mana.percent()*100}% MP/turn")
    print(f"Expected HP regen: {int(100 * 0.03)} per turn")
    print(f"Expected MP regen: {int(30 * 0.02)} per turn")
    
    # Create combatant
    stats = CombatStats(
        max_hp=100, current_hp=70,  # Damaged
        max_mana=30, current_mana=10,  # Low mana
        physical_attack=50, magic_attack=50, defense=10
    )
    combatant = Combatant(
        combatant_id="player1",
        name="Warrior",
        is_player=True,
        stats=stats,
        character_stats=character  # Link character stats for rune effects
    )
    
    print(f"\nInitial HP: {combatant.stats.current_hp}/{combatant.stats.max_hp}")
    print(f"Initial MP: {combatant.stats.current_mana}/{combatant.stats.max_mana}")
    
    # Process turn end (should trigger regen)
    messages = combatant.process_turn_end()
    for msg in messages:
        print(msg)
    
    print(f"\nAfter turn HP: {combatant.stats.current_hp}/{combatant.stats.max_hp}")
    print(f"After turn MP: {combatant.stats.current_mana}/{combatant.stats.max_mana}")


def test_shield_generation():
    """Test Blood Shield and Arcane Shield per turn"""
    print("\n" + "="*70)
    print("TEST: BLOOD SHIELD & ARCANE SHIELD GENERATION")
    print("="*70)
    
    # Setup character with shield runes
    character = CharacterStats(hp=200, max_hp=200, mp=50, max_mp=50)
    system = RuneSystem()
    core_runes = ItemRunes(item_type=EquipmentType.CORE, item_level=10, system=system)
    
    # Attach Blood Shield and Arcane Shield
    blood_shield = build_core_rune(RuneType.BLOOD_SHIELD, level=2)  # 6% HP as TS
    arcane_shield = build_core_rune(RuneType.ARCANE_SHIELD, level=1)  # 4% MP as TS
    core_runes.attach(blood_shield)
    core_runes.attach(arcane_shield)
    
    apply_core_runes_to_character(character, core_runes)
    
    print(f"Blood Shield: {blood_shield.percent()*100}% max HP as TS/turn")
    print(f"Arcane Shield: {arcane_shield.percent()*100}% max MP as TS/turn")
    print(f"Expected TS from Blood: {int(200 * 0.06)}")
    print(f"Expected TS from Arcane: {int(50 * 0.04)}")
    
    stats = CombatStats(
        max_hp=200, current_hp=200,
        max_mana=50, current_mana=50,
        physical_attack=50, magic_attack=50, defense=10,
        temporary_shield=0, max_shield=100
    )
    combatant = Combatant(
        combatant_id="player1",
        name="Mage",
        is_player=True,
        stats=stats,
        character_stats=character
    )
    
    print(f"\nInitial TS: {combatant.stats.temporary_shield}")
    
    # Turn 1
    messages = combatant.process_turn_end()
    for msg in messages:
        print(msg)
    print(f"After Turn 1 TS: {combatant.stats.temporary_shield}")
    
    # Turn 2
    messages = combatant.process_turn_end()
    for msg in messages:
        print(msg)
    print(f"After Turn 2 TS: {combatant.stats.temporary_shield}")


def test_mana_cost_reduction():
    """Test Efficiency rune reducing mana costs"""
    print("\n" + "="*70)
    print("TEST: MANA COST REDUCTION (EFFICIENCY RUNE)")
    print("="*70)
    
    # Setup character with Efficiency rune
    character = CharacterStats(hp=100, max_hp=100, mp=100, max_mp=100)
    system = RuneSystem()
    core_runes = ItemRunes(item_type=EquipmentType.CORE, item_level=10, system=system)
    
    efficiency = build_core_rune(RuneType.EFFICIENCY, level=3)  # 16% cost reduction
    core_runes.attach(efficiency)
    apply_core_runes_to_character(character, core_runes)
    
    print(f"Efficiency rune: {efficiency.percent()*100}% mana cost reduction")
    
    stats = CombatStats(
        max_hp=100, current_hp=100,
        max_mana=100, current_mana=100,
        physical_attack=80, magic_attack=60, defense=10
    )
    combatant = Combatant(
        combatant_id="player1",
        name="Mage",
        is_player=True,
        stats=stats,
        character_stats=character
    )
    
    # Create combat state
    enemy_stats = CombatStats(
        max_hp=150, current_hp=150,
        max_mana=30, current_mana=30,
        physical_attack=30, magic_attack=20, defense=5
    )
    enemy = Combatant("enemy1", "Goblin", False, enemy_stats)
    
    combat = CombatState(player_party=[combatant], enemy_party=[enemy])
    
    # Use Fire Ball skill (normally 25 mana)
    skill = ALL_SKILLS["fire_ball"]
    print(f"\nSkill: {skill.name}")
    print(f"Base mana cost: 25")
    print(f"After 16% reduction: {int(25 * 0.84)}")
    print(f"MP before: {combatant.stats.current_mana}")
    
    messages = combat.execute_skill(combatant, skill, [enemy])
    for msg in messages[:3]:  # Show first few messages
        print(msg)
    
    print(f"MP after: {combatant.stats.current_mana}")
    expected_mp = 100 - int(25 * 0.84)
    print(f"Expected MP: {expected_mp}")


def test_skill_damage_bonus():
    """Test Strength rune increasing skill damage"""
    print("\n" + "="*70)
    print("TEST: SKILL DAMAGE BONUS (STRENGTH RUNE)")
    print("="*70)
    
    # Setup character with Strength rune
    character = CharacterStats(hp=100, max_hp=100, mp=100, max_mp=100)
    system = RuneSystem()
    core_runes = ItemRunes(item_type=EquipmentType.CORE, item_level=10, system=system)
    
    strength = build_core_rune(RuneType.STRENGTH, level=4)  # 20% damage bonus
    core_runes.attach(strength)
    apply_core_runes_to_character(character, core_runes)
    
    print(f"Strength rune: {strength.percent()*100}% skill damage bonus")
    
    stats = CombatStats(
        max_hp=100, current_hp=100,
        max_mana=100, current_mana=100,
        physical_attack=100, magic_attack=80, defense=10,
        temporary_shield=0, max_shield=100
    )
    combatant = Combatant(
        combatant_id="player1",
        name="Warrior",
        is_player=True,
        stats=stats,
        character_stats=character
    )
    
    enemy_stats = CombatStats(
        max_hp=300, current_hp=300,
        max_mana=30, current_mana=30,
        physical_attack=30, magic_attack=20, defense=5,
        temporary_shield=100, max_shield=100
    )
    enemy = Combatant("enemy1", "Boss", False, enemy_stats)
    
    combat = CombatState(player_party=[combatant], enemy_party=[enemy])
    
    # Use Strikes skill (70% damage = 70 base, +20% from rune = 84)
    skill = ALL_SKILLS["strikes"]
    print(f"\nSkill: {skill.name} (70% physical damage)")
    print(f"Physical attack: {combatant.stats.physical_attack}")
    print(f"Base skill damage: {int(100 * 0.7)}")
    print(f"With 20% Strength bonus: {int(70 * 1.2)}")
    
    print(f"\nEnemy HP before: {enemy.stats.current_hp}")
    print(f"Enemy TS before: {enemy.stats.temporary_shield}")
    
    messages = combat.execute_skill(combatant, skill, [enemy])
    for msg in messages:
        print(msg)
    
    print(f"\nEnemy HP after: {enemy.stats.current_hp}")
    print(f"Enemy TS after: {enemy.stats.temporary_shield}")


if __name__ == "__main__":
    test_per_turn_regen()
    test_shield_generation()
    test_mana_cost_reduction()
    test_skill_damage_bonus()
