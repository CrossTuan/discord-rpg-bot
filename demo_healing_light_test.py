import random
from combat import Combatant, CombatStats, CombatState
from skills import ALL_SKILLS
from weapons import create_weapon


def build_party():
    # Caster
    caster_stats = CombatStats(
        max_hp=500, current_hp=350,
        max_mana=300, current_mana=300,
        physical_attack=50,
        magic_attack=50,
        defense=0,
        temporary_shield=0,
        max_shield=0,
    )
    caster = Combatant(
        combatant_id="P1",
        name="Cleric",
        is_player=True,
        stats=caster_stats,
    )

    # Ally
    ally_stats = CombatStats(
        max_hp=600, current_hp=300,
        max_mana=150, current_mana=120,
        physical_attack=30,
        magic_attack=30,
        defense=0,
        temporary_shield=0,
        max_shield=0,
    )
    ally = Combatant(
        combatant_id="P2",
        name="Warrior",
        is_player=True,
        stats=ally_stats,
    )
    # Equip a weapon to provide crit chance; force 100% to demonstrate heal crit
    weapon = create_weapon("training_sword", level=1)
    wstats = weapon.stats()
    # Force crit chance to 100% for demonstration
    wstats.crit_chance = 1.0
    caster.weapon_stats = wstats

    return [caster, ally]


def run_demo():
    random.seed(1)
    party = build_party()
    caster = party[0]
    ally = party[1]
    combat = CombatState(player_party=party, enemy_party=[])

    skill = ALL_SKILLS["healing_light"]
    targets = party  # ALL_ALLIES

    print("=" * 70)
    print("Test: Healing Light crit behavior")
    print("Before:")
    print(f"  {caster.name} HP: {caster.stats.current_hp}/{caster.stats.max_hp}")
    print(f"  {ally.name} HP: {ally.stats.current_hp}/{ally.stats.max_hp}")

    msgs = combat.execute_skill(caster, skill, targets)
    print("\nMessages:")
    for m in msgs:
        print("-", m)

    print("\nAfter:")
    print(f"  {caster.name} HP: {caster.stats.current_hp}/{caster.stats.max_hp}")
    print(f"  {ally.name} HP: {ally.stats.current_hp}/{ally.stats.max_hp}")


if __name__ == "__main__":
    run_demo()
