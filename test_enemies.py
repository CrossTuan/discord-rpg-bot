"""
Test enemy system - spawn encounters, elite variants, boss scaling
"""

from enemies import (
    spawn_encounter, spawn_boss, create_boar, create_wolf, 
    create_elite_variant, EnemyType
)


def test_normal_enemies():
    """Test tạo kẻ địch bình thường"""
    print("=" * 70)
    print("TEST: NORMAL ENEMIES")
    print("=" * 70)
    
    print("\n1. Boar Lv1:")
    boar = create_boar(1)
    print(f"   {boar.display_name} Lv{boar.level}")
    print(f"   HP: {boar.stats.hp} | TS: {boar.stats.ts}")
    print(f"   Def: {boar.stats.defense} | Res: {boar.stats.resistance}")
    print(f"   ATK: {boar.stats.attack} (slash {boar.stats.slash}, impact {boar.stats.impact}, pierce {boar.stats.pierce})")
    print(f"   Crit: {boar.stats.crit_chance*100}%")
    print(f"   Attacks: {[a.name for a in boar.attacks]}")
    print(f"   Loot: {boar.loot.exp} EXP + {boar.loot.gold}G")
    
    print("\n2. Wolf Lv5:")
    wolf = create_wolf(5)
    print(f"   {wolf.display_name} Lv{wolf.level}")
    print(f"   HP: {wolf.stats.hp} | TS: {wolf.stats.ts}")
    print(f"   Def: {wolf.stats.defense} | Res: {wolf.stats.resistance}")
    print(f"   ATK: {wolf.stats.attack} (slash {wolf.stats.slash}, impact {wolf.stats.impact}, pierce {wolf.stats.pierce})")
    print(f"   Crit: {wolf.stats.crit_chance*100}%")
    print(f"   Attacks:")
    for attack in wolf.attacks:
        status_info = f", {attack.status_chance*100}% {attack.status_type.value}" if attack.status_type else ""
        print(f"      - {attack.name}: {attack.damage_multiplier*100}% ATK{status_info}")
    print(f"   Loot: {wolf.loot.exp} EXP + {wolf.loot.gold}G")


def test_elite_variant():
    """Test tạo elite variant"""
    print("\n" + "=" * 70)
    print("TEST: ELITE VARIANTS")
    print("=" * 70)
    
    # Normal boar
    normal_boar = create_boar(1)
    print("\nNormal Boar Lv1:")
    print(f"   HP: {normal_boar.stats.hp} | TS: {normal_boar.stats.ts}")
    print(f"   ATK: {normal_boar.stats.attack}")
    print(f"   Loot: {normal_boar.loot.exp} EXP + {normal_boar.loot.gold}G")
    
    # Elite boar
    elite_boar, elite_prefix = create_elite_variant(normal_boar)
    print(f"\n{elite_prefix} Boar (Elite) Lv1:")
    print(f"   HP: {elite_boar.stats.hp} (+{elite_boar.stats.hp - normal_boar.stats.hp}) | TS: {elite_boar.stats.ts}")
    print(f"   ATK: {elite_boar.stats.attack} (+{elite_boar.stats.attack - normal_boar.stats.attack})")
    print(f"   Loot: {elite_boar.loot.exp} EXP (+{elite_boar.loot.exp - normal_boar.loot.exp}) + {elite_boar.loot.gold}G (+{elite_boar.loot.gold - normal_boar.loot.gold})")
    print(f"   Special: Attacks have 100% chance to inflict {elite_prefix} status")
    
    # Normal wolf
    print("\n" + "-" * 70)
    normal_wolf = create_wolf(5)
    print("\nNormal Wolf Lv5:")
    print(f"   HP: {normal_wolf.stats.hp} | TS: {normal_wolf.stats.ts}")
    print(f"   ATK: {normal_wolf.stats.attack}")
    print(f"   Loot: {normal_wolf.loot.exp} EXP + {normal_wolf.loot.gold}G")
    
    # Elite wolf
    elite_wolf, elite_prefix = create_elite_variant(normal_wolf)
    print(f"\n{elite_prefix} Wolf (Elite) Lv5:")
    print(f"   HP: {elite_wolf.stats.hp} (+{elite_wolf.stats.hp - normal_wolf.stats.hp}) | TS: {elite_wolf.stats.ts}")
    print(f"   ATK: {elite_wolf.stats.attack} (+{elite_wolf.stats.attack - normal_wolf.stats.attack})")
    print(f"   Loot: {elite_wolf.loot.exp} EXP (+{elite_wolf.loot.exp - normal_wolf.loot.exp}) + {elite_wolf.loot.gold}G (+{elite_wolf.loot.gold - normal_wolf.loot.gold})")
    print(f"   Special: Attacks have 100% chance to inflict {elite_prefix} status")


def test_boss_scaling():
    """Test boss scaling theo party size"""
    print("\n" + "=" * 70)
    print("TEST: BOSS PARTY SCALING")
    print("=" * 70)
    
    for party_size in [1, 2, 3, 4, 5]:
        boss_enemy = spawn_boss("alpha_great_wolf", party_size)
        boss = boss_enemy.definition
        
        scaling_pct = {1: 100, 2: 125, 3: 150, 4: 175, 5: 200}[party_size]
        
        print(f"\nParty size {party_size} ({scaling_pct}% stats):")
        print(f"   {boss.display_name}")
        print(f"   HP: {boss.stats.hp}")
        print(f"   Def: {boss.stats.defense} | Res: {boss.stats.resistance}")
        print(f"   ATK: {boss.stats.attack} (slash {boss.stats.slash})")
        print(f"   Crit: {boss.stats.crit_chance*100}% | Crit Dmg: {boss.stats.crit_damage*100}%")
        print(f"   Attacks:")
        for attack in boss.attacks:
            charge_info = " [2-TURN]" if attack.is_charging else ""
            debuff_info = f" [{attack.debuff_type} -{attack.debuff_value*100}%]" if attack.debuff_type else ""
            print(f"      {attack.weight}% - {attack.name}: {attack.damage_multiplier*100}% ATK{charge_info}{debuff_info}")
            if attack.special_text:
                print(f"         → Turn 1: '{attack.special_text}'")
        print(f"   Loot: {boss.loot.exp} EXP + {boss.loot.gold}G")


def test_encounter_spawn():
    """Test spawn encounter ngẫu nhiên"""
    print("\n" + "=" * 70)
    print("TEST: RANDOM ENCOUNTER SPAWNING")
    print("=" * 70)
    
    print("\nSpawning 10 encounters in Area 1 (Lv 1-7):")
    print("-" * 70)
    
    for i in range(10):
        enemies = spawn_encounter("area_1", (1, 7))
        
        if not enemies:
            continue
        
        encounter_type = "ELITE" if enemies[0].enemy_type == EnemyType.ELITE else "Normal"
        print(f"\nEncounter {i+1} [{encounter_type}] - {len(enemies)} enemy(ies):")
        
        for enemy in enemies:
            print(f"   • {enemy.get_display_name()}")
            print(f"     HP: {enemy.current_hp} | ATK: {enemy.definition.stats.attack}")
            if enemy.enemy_type == EnemyType.ELITE:
                print(f"     Elite Bonus: 200% stats, TS={enemy.current_ts}, guaranteed {enemy.elite_prefix} status")


def test_attack_selection():
    """Test chọn đòn đánh"""
    print("\n" + "=" * 70)
    print("TEST: ATTACK SELECTION")
    print("=" * 70)
    
    # Wolf with multiple attacks
    wolf_def = create_wolf(5)
    from enemies import Enemy
    wolf_enemy = Enemy(definition=wolf_def, enemy_type=EnemyType.NORMAL)
    
    print("\nWolf attacks 10 times:")
    attack_counts = {}
    for i in range(10):
        attack = wolf_enemy.choose_attack()
        attack_counts[attack.name] = attack_counts.get(attack.name, 0) + 1
        print(f"   Turn {i+1}: {attack.name} ({attack.damage_multiplier*100}% ATK)")
    
    print(f"\nAttack distribution:")
    for name, count in attack_counts.items():
        print(f"   {name}: {count}/10 times")
    
    # Boss with charging attack
    print("\n" + "-" * 70)
    boss_enemy = spawn_boss("alpha_great_wolf", 1)
    
    print("\nAlpha Great Wolf attacks 10 times:")
    for i in range(10):
        attack = boss_enemy.choose_attack()
        
        if attack.is_charging and boss_enemy.is_charging:
            print(f"   Turn {i+1}: {attack.name} - CHARGING! '{attack.special_text}'")
        elif attack.is_charging and not boss_enemy.is_charging:
            print(f"   Turn {i+1}: {attack.name} - RELEASED! ({attack.damage_multiplier*100}% ATK)")
        else:
            debuff_info = f" [{attack.debuff_type}]" if attack.debuff_type else ""
            all_info = " [AOE]" if attack.hits_all else ""
            print(f"   Turn {i+1}: {attack.name} ({attack.damage_multiplier*100}% ATK){all_info}{debuff_info}")


if __name__ == "__main__":
    test_normal_enemies()
    test_elite_variant()
    test_boss_scaling()
    test_encounter_spawn()
    test_attack_selection()
