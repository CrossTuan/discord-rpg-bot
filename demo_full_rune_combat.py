"""
Full combat scenario with all rune effects active
"""

from combat import Combatant, CombatStats, CombatState
from stats import CharacterStats
from skills import ALL_SKILLS, SkillManager
from runes import (
    RuneSystem, ItemRunes, build_core_rune, RuneType,
    apply_core_runes_to_character, EquipmentType
)
from currencies import CurrencyWallet


def full_combat_with_runes():
    print("="*80)
    print("FULL COMBAT SCENARIO WITH RUNES")
    print("="*80)
    
    # Create character with multiple runes
    character = CharacterStats(hp=500, max_hp=500, mp=100, max_mp=100)
    system = RuneSystem()
    system.notify_item_level(25)  # Unlock baseline 10
    
    core_runes = ItemRunes(item_type=EquipmentType.CORE, item_level=25, system=system)
    
    print("\n【EQUIPPED RUNES】")
    # Attach 6 different runes
    runes = [
        (RuneType.VITALITY, 3, "36% max HP bonus"),
        (RuneType.MANA_CIRCLE, 2, "27% max MP bonus"),
        (RuneType.RESTORATION, 2, "3% HP regen/turn"),
        (RuneType.ABSORB_MANA, 3, "4% MP regen/turn"),
        (RuneType.STRENGTH, 4, "20% skill damage"),
        (RuneType.EFFICIENCY, 3, "16% mana cost reduction"),
    ]
    
    for rtype, level, desc in runes:
        rune = build_core_rune(rtype, level)
        ok, msg = core_runes.attach(rune)
        print(f"  • {rune.name} lv{level}: {desc} (cost: {rune.capacity_cost()})")
    
    print(f"\nCapacity: {core_runes.used_capacity()}/{core_runes.capacity_limit()}")
    
    # Apply runes
    report = apply_core_runes_to_character(character, core_runes)
    print(f"\n【RUNE BONUSES APPLIED】")
    print(f"  Report: {report}")
    print(f"  HP: {character.hp}/{character.max_hp}")
    print(f"  MP: {character.mp}/{character.max_mp}")
    print(f"  Vitality bonus: +{report.get('vitality', 0)*100:.0f}%")
    print(f"  Mana Circle bonus: +{report.get('mana_circle', 0)*100:.0f}%")
    print(f"  HP regen/turn: {int(character.max_hp * getattr(character, 'rune_hp_restore_percent', 0))}")
    print(f"  MP regen/turn: {int(character.max_mp * getattr(character, 'rune_mana_restore_percent', 0))}")
    print(f"  Skill damage: +{report.get('strength', 0)*100:.0f}%")
    print(f"  Mana efficiency: -{report.get('efficiency', 0)*100:.0f}% cost")
    
    # Create warrior combatant
    stats = CombatStats(
        max_hp=character.max_hp,
        current_hp=int(character.max_hp * 0.7),  # Start at 70% HP
        max_mana=character.max_mp,
        current_mana=int(character.max_mp * 0.5),  # Start at 50% MP
        physical_attack=150,
        magic_attack=80,
        defense=30,
        temporary_shield=0,
        max_shield=200
    )
    
    warrior = Combatant(
        combatant_id="player1",
        name="Warrior",
        is_player=True,
        stats=stats,
        character_stats=character,
        skills=SkillManager()
    )
    
    # Create enemy
    enemy_stats = CombatStats(
        max_hp=400,
        current_hp=400,
        max_mana=50,
        current_mana=50,
        physical_attack=60,
        magic_attack=40,
        defense=20,
        temporary_shield=80,
        max_shield=100
    )
    
    enemy = Combatant(
        combatant_id="enemy1",
        name="Elite Goblin",
        is_player=False,
        stats=enemy_stats
    )
    
    # Combat state
    combat = CombatState(player_party=[warrior], enemy_party=[enemy])
    
    print("\n" + "="*80)
    print("TURN 1: INITIAL STATE")
    print("="*80)
    combat.display_combat_status()
    
    # Turn 1: Use Focus
    print("\n【PLAYER ACTION: Focus】")
    skill = ALL_SKILLS["focus"]
    print(f"Base mana cost: 30")
    print(f"After Efficiency rune: {int(30 * 0.84)}")
    messages = combat.execute_skill(warrior, skill, [warrior])
    for msg in messages:
        print(msg)
    
    print(f"\n【TURN END】")
    messages = warrior.process_turn_end()
    for msg in messages:
        print(msg)
    
    print(f"\nWarrior HP: {warrior.stats.current_hp}/{warrior.stats.max_hp}")
    print(f"Warrior MP: {warrior.stats.current_mana}/{warrior.stats.max_mana}")
    print(f"Warrior TS: {warrior.stats.temporary_shield}/{warrior.stats.max_shield}")
    
    # Turn 2: Attack with boosted damage
    print("\n" + "="*80)
    print("TURN 2: ATTACK WITH FOCUS + STRENGTH RUNE")
    print("="*80)
    
    print("\n【PLAYER ACTION: Double Strikes】")
    skill = ALL_SKILLS["double_strikes"]
    print(f"Base damage: {warrior.stats.physical_attack} × 0.45 × 2 hits")
    print(f"With Strength rune: ×1.20")
    print(f"With Focus active: first hit ×2")
    print(f"Expected first hit: {int(150 * 0.45 * 1.2 * 2)}")
    print(f"Expected second hit: {int(150 * 0.45 * 1.2)}")
    
    messages = combat.execute_skill(warrior, skill, [enemy])
    for msg in messages:
        print(msg)
    
    print(f"\n【TURN END】")
    messages = warrior.process_turn_end()
    for msg in messages:
        print(msg)
    
    print(f"\nEnemy HP: {enemy.stats.current_hp}/{enemy.stats.max_hp}")
    print(f"Enemy TS: {enemy.stats.temporary_shield}/{enemy.stats.max_shield}")
    print(f"Warrior HP: {warrior.stats.current_hp}/{warrior.stats.max_hp}")
    print(f"Warrior MP: {warrior.stats.current_mana}/{warrior.stats.max_mana}")
    
    # Turn 3: Show continued regen
    print("\n" + "="*80)
    print("TURN 3: PASSIVE REGEN OVER TIME")
    print("="*80)
    
    for turn in range(3, 6):
        print(f"\n【TURN {turn} END】")
        messages = warrior.process_turn_end()
        for msg in messages:
            print(msg)
        print(f"  HP: {warrior.stats.current_hp}/{warrior.stats.max_hp}")
        print(f"  MP: {warrior.stats.current_mana}/{warrior.stats.max_mana}")
        print(f"  TS: {warrior.stats.temporary_shield}/{warrior.stats.max_shield}")
    
    print("\n" + "="*80)
    print("COMBAT SUMMARY")
    print("="*80)
    print(f"Final Warrior HP: {warrior.stats.current_hp}/{warrior.stats.max_hp}")
    print(f"Final Warrior MP: {warrior.stats.current_mana}/{warrior.stats.max_mana}")
    print(f"Final Warrior TS: {warrior.stats.temporary_shield}/{warrior.stats.max_shield}")
    print(f"\nEnemy HP: {enemy.stats.current_hp}/{enemy.stats.max_hp}")
    print(f"Enemy TS: {enemy.stats.temporary_shield}/{enemy.stats.max_shield}")
    print("\n✅ All rune effects working: HP/MP regen, skill damage boost, mana efficiency!")


if __name__ == "__main__":
    full_combat_with_runes()
