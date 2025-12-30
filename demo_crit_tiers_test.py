"""
Demo: Create a Lv10 character with all base stats 10, equip a Core (no runes),
and only a Longsword configured to 120% crit chance with Overpower rune lv10.
Then attack a dummy target with 100000 HP, 0 DEF/RES: 20 basic attacks and 20 Strikes.
"""
import random
from combat import Combatant, CombatStats, CombatState
from skills import ALL_SKILLS
from weapons import create_weapon
from equipment import EquipmentType
from runes import ItemRunes, RuneSystem, build_weapon_rune, RuneType, apply_weapon_runes_to_weapon


def extract_damage(messages):
    total = 0
    hits = []
    for msg in messages:
        # Examples: "💥 Dummy nhận 123 sát thương! (...)"
        if "nhận" in msg and "sát thương" in msg:
            try:
                parts = msg.split("nhận")[1]
                num = parts.strip().split(" ")[0]
                dmg = int(num)
                total += dmg
                hits.append(dmg)
            except Exception:
                pass
    return total, hits


def build_player_with_long_sword():
    # Build training sword with NO runes
    system = RuneSystem()
    
    # Character stats for weapon scaling: 30 STR, 10 DEX, 10 INT, 10 FAI
    char_stats = {"str": 30, "dex": 10, "int": 10, "fai": 10}
    
    weapon = create_weapon("training_sword", level=10, rune_system=system)
    weapon.character_stats = char_stats  # Set character stats for scaling
    wstats = weapon.stats()

    # No runes attached

    # Character combat stats: Lv10, all stats 10 → keep simple combat-oriented stats
    stats = CombatStats(
        max_hp=500, current_hp=500,
        max_mana=200, current_mana=200,
        physical_attack=100,  # base physical attack
        magic_attack=50,
        defense=0,
        temporary_shield=0,
        max_shield=0,
    )

    player = Combatant(
        combatant_id="P1",
        name="Tester",
        is_player=True,
        stats=stats,
        weapon_stats=wstats,
    )
    return player


def build_dummy():
    enemy_stats = CombatStats(
        max_hp=100000, current_hp=100000,
        max_mana=0, current_mana=0,
        physical_attack=0,
        magic_attack=0,
        defense=0,
        temporary_shield=0,
        max_shield=0,
    )
    enemy = Combatant(
        combatant_id="E1",
        name="Dummy",
        is_player=False,
        stats=enemy_stats,
    )
    return enemy


def run_demo():
    print("=" * 70)
    print("DEMO: Training Sword (No Runes)")
    print("Character Stats: 30 STR, 10 DEX, 10 INT, 10 FAI")
    print("=" * 70)
    random.seed(42)

    player = build_player_with_long_sword()
    enemy = build_dummy()
    combat = CombatState(player_party=[player], enemy_party=[enemy])

    # Show weapon stats
    print(f"\nWeapon stats:")
    print(f"  Base Attack: 20 (5 slash + 10 impact + 5 pierce)")
    print(f"  Scaling: 0% (no scaling)")
    print(f"  Total Attack: 20")
    print(f"  Actual Attack: {player.weapon_stats.attack}")
    print(f"  Crit Chance: {player.weapon_stats.crit_chance * 100:.1f}%")
    print(f"  Crit Damage: x{player.weapon_stats.crit_damage:.2f}")
    print(f"  Expected basic damage: 20*50% = 10, RNG 90-110% = 9-11")

    # 20 basic attacks
    print("\n-- 20 Basic Attacks --")
    total_basic = 0
    enemy.stats.current_hp = enemy.stats.max_hp
    for i in range(20):
        msgs = combat.execute_basic_attack(player, enemy)
        t, hits = extract_damage(msgs)
        total_basic += t
        print(f"#{i+1:02d} dmg={t} | {' | '.join(msgs)}")
        # reset enemy hp for independent hit review
        enemy.stats.current_hp = enemy.stats.max_hp

    print("\nSUMMARY")
    print(f"Basic total over 20: {total_basic}")
    print(f"Basic average damage: {total_basic / 20:.1f}")


if __name__ == "__main__":
    run_demo()
