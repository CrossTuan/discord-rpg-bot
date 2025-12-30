from combat import *
from skills import *
from currencies import CurrencyWallet
from classes import CharacterClass
from character_progression import CharacterProgression


def test_skill_learning():
    """Test học skills"""
    print("=" * 70)
    print("TEST: HỌC SKILLS")
    print("=" * 70)
    
    # Tạo character
    wallet = CurrencyWallet(gold=5000, magic_stone=500)
    skill_manager = SkillManager()
    
    print(f"\n💰 Wallet: {wallet.gold} gold, {wallet.magic_stone} magic stone")
    print(f"📚 Unlocked skills: {len(skill_manager.unlocked_skills)}")
    
    # Học jobless skills (free)
    print("\n【HỌC JOBLESS SKILLS】")
    result = skill_manager.unlock_skill("stance_attack", wallet)
    print(result['message'])
    
    result = skill_manager.unlock_skill("stance_defend", wallet)
    print(result['message'])
    
    result = skill_manager.unlock_skill("stance_parry", wallet)
    print(result['message'])
    
    # Học trainee warrior skills
    print("\n【HỌC TRAINEE WARRIOR SKILLS】")
    result = skill_manager.unlock_skill("strikes", wallet)
    print(result['message'])
    
    result = skill_manager.unlock_skill("double_strikes", wallet)
    print(result['message'])
    
    result = skill_manager.unlock_skill("focus", wallet)
    print(result['message'])
    
    result = skill_manager.unlock_skill("taunt", wallet)
    print(result['message'])
    
    print(f"\n💰 Wallet sau khi học: {wallet.gold} gold, {wallet.magic_stone} magic stone")
    print(f"📚 Total unlocked: {len(skill_manager.unlocked_skills)} skills")
    
    # Display skills
    print("\n" + skill_manager.display_skills(CharacterClass.TRAINEE_WARRIOR))


def test_basic_combat():
    """Test combat cơ bản"""
    print("\n" + "=" * 70)
    print("TEST: COMBAT CƠ BẢN (FIGHT)")
    print("=" * 70)
    
    # Tạo player
    player_stats = CombatStats(
        max_hp=500,
        current_hp=500,
        max_mana=30,
        current_mana=30,
        physical_attack=80,
        magic_attack=50,
        defense=30,
        temporary_shield=100,
        max_shield=100
    )
    
    player = Combatant(
        combatant_id="player_1",
        name="Warrior",
        is_player=True,
        stats=player_stats,
        position=0
    )
    
    # Tạo enemies
    enemy1 = create_simple_enemy("Goblin", level=3, position=0)
    enemy2 = create_simple_enemy("Orc", level=4, position=1)
    
    # Tạo combat
    combat = CombatState(
        player_party=[player],
        enemy_party=[enemy1, enemy2]
    )
    
    # Turn 1
    combat.display_combat_status()
    
    print("\n【PLAYER TURN】")
    # Player attacks enemy1
    messages = combat.execute_basic_attack(player, enemy1)
    for msg in messages:
        combat.log(msg)
    
    print("\n【ENEMY TURN】")
    # Enemies attack back
    target = combat.select_random_target(combat.player_party)
    messages = combat.execute_basic_attack(enemy1, target)
    for msg in messages:
        combat.log(msg)
    
    target = combat.select_random_target(combat.player_party)
    messages = combat.execute_basic_attack(enemy2, target)
    for msg in messages:
        combat.log(msg)
    
    combat.turn += 1
    combat.display_combat_status()


def test_skill_combat():
    """Test combat với skills"""
    print("\n" + "=" * 70)
    print("TEST: COMBAT VỚI SKILLS")
    print("=" * 70)
    
    # Tạo player với skills
    wallet = CurrencyWallet(gold=5000, magic_stone=500)
    skill_manager = SkillManager()
    
    # Unlock một số skills
    skill_manager.unlock_skill("stance_attack", wallet)
    skill_manager.unlock_skill("strikes", wallet)
    skill_manager.unlock_skill("double_strikes", wallet)
    skill_manager.unlock_skill("focus", wallet)
    
    player_stats = CombatStats(
        max_hp=500,
        current_hp=500,
        max_mana=30,
        current_mana=30,
        physical_attack=80,
        magic_attack=50,
        defense=30,
        temporary_shield=100,
        max_shield=100
    )
    
    player = Combatant(
        combatant_id="player_warrior",
        name="Warrior",
        is_player=True,
        stats=player_stats,
        skills=skill_manager,
        position=0
    )
    
    enemy = create_simple_enemy("goblin", 1)
    
    # Combat
    combat = CombatState(
        player_party=[player],
        enemy_party=[enemy]
    )
    
    # Turn 1: Stance Attack
    combat.display_combat_status()
    print("\n【TURN 1: Player uses Stance: Attack】")
    skill = ALL_SKILLS["stance_attack"]
    messages = combat.execute_skill(player, skill, [player])
    for msg in messages:
        combat.log(msg)
    
    # Enemy attacks
    print("\n【ENEMY TURN】")
    target = combat.select_random_target(combat.player_party)
    messages = combat.execute_basic_attack(enemy, target)
    for msg in messages:
        combat.log(msg)
    
    combat.turn += 1
    
    # Turn 2: Stance Attack again
    combat.display_combat_status()
    print("\n【TURN 2: Player uses Stance: Attack x2】")
    messages = combat.execute_skill(player, skill, [player])
    for msg in messages:
        combat.log(msg)
    
    # Enemy attacks
    print("\n【ENEMY TURN】")
    target = combat.select_random_target(combat.player_party)
    messages = combat.execute_basic_attack(enemy, target)
    for msg in messages:
        combat.log(msg)
    
    combat.turn += 1
    
    # Turn 3: Focus
    combat.display_combat_status()
    print("\n【TURN 3: Player uses Focus】")
    focus_skill = ALL_SKILLS["focus"]
    messages = combat.execute_skill(player, focus_skill, [player])
    for msg in messages:
        combat.log(msg)
    
    # Enemy attacks
    print("\n【ENEMY TURN】")
    target = combat.select_random_target(combat.player_party)
    messages = combat.execute_basic_attack(enemy, target)
    for msg in messages:
        combat.log(msg)
    
    combat.turn += 1
    
    # Turn 4: Double Strikes with Focus bonus
    combat.display_combat_status()
    print("\n【TURN 4: Player uses Double Strikes (with Focus x2)】")
    double_strikes = ALL_SKILLS["double_strikes"]
    messages = combat.execute_skill(player, double_strikes, [enemy])
    for msg in messages:
        combat.log(msg)
    
    # Check enemy status
    if enemy.is_alive():
        print("\n【ENEMY TURN】")
        target = combat.select_random_target(combat.player_party)
        messages = combat.execute_basic_attack(enemy, target)
        for msg in messages:
            combat.log(msg)
    
    combat.turn += 1
    combat.display_combat_status()
    
    # Check kết quả
    result = combat.check_combat_end()
    if result == "victory":
        print("\n🎉 VICTORY! Player wins!")
    elif result == "defeat":
        print("\n💀 DEFEAT! Player lost!")
    else:
        print("\n⚔️ Combat continues...")


def test_mage_skills():
    """Test mage skills"""
    print("\n" + "=" * 70)
    print("TEST: MAGE SKILLS")
    print("=" * 70)
    
    # Tạo mage
    wallet = CurrencyWallet(gold=5000, magic_stone=500)
    skill_manager = SkillManager()
    
    # Unlock mage skills
    skill_manager.unlock_skill("energy_ball", wallet)
    skill_manager.unlock_skill("fire_ball", wallet)
    skill_manager.unlock_skill("meditation", wallet)
    skill_manager.unlock_skill("magic_shield", wallet)
    
    mage_stats = CombatStats(
        max_hp=300,
        current_hp=300,
        max_mana=30,
        current_mana=30,
        physical_attack=30,
        magic_attack=100,
        defense=15,
        temporary_shield=100,
        max_shield=100
    )
    
    mage = Combatant(
        combatant_id="player_1",
        name="Mage",
        is_player=True,
        stats=mage_stats,
        skills=skill_manager,
        position=0
    )
    
    # Enemies
    enemy1 = create_simple_enemy("Goblin", level=3, position=0)
    enemy2 = create_simple_enemy("Orc", level=3, position=1)
    
    combat = CombatState(
        player_party=[mage],
        enemy_party=[enemy1, enemy2]
    )
    
    # Turn 1: Magic Shield
    combat.display_combat_status()
    print("\n【TURN 1: Mage uses Magic Shield】")
    shield_skill = ALL_SKILLS["magic_shield"]
    messages = combat.execute_skill(mage, shield_skill, [mage])
    for msg in messages:
        combat.log(msg)
    
    # Enemies attack
    print("\n【ENEMY TURN】")
    messages = combat.execute_basic_attack(enemy1, mage)
    for msg in messages:
        combat.log(msg)
    messages = combat.execute_basic_attack(enemy2, mage)
    for msg in messages:
        combat.log(msg)
    
    combat.turn += 1
    
    # Turn 2: Fire Ball
    combat.display_combat_status()
    print("\n【TURN 2: Mage uses Fire Ball on Goblin】")
    fireball = ALL_SKILLS["fire_ball"]
    messages = combat.execute_skill(mage, fireball, [enemy1])
    for msg in messages:
        combat.log(msg)
    
    # Enemies attack
    print("\n【ENEMY TURN】")
    if enemy1.is_alive():
        messages = combat.execute_basic_attack(enemy1, mage)
        for msg in messages:
            combat.log(msg)
    messages = combat.execute_basic_attack(enemy2, mage)
    for msg in messages:
        combat.log(msg)
    
    combat.turn += 1
    
    # Turn 3: Meditation
    combat.display_combat_status()
    print("\n【TURN 3: Mage uses Meditation】")
    meditation = ALL_SKILLS["meditation"]
    messages = combat.execute_skill(mage, meditation, [mage])
    for msg in messages:
        combat.log(msg)
    
    combat.turn += 1
    combat.display_combat_status()


def test_class_change_skill_retention():
    """Test giữ skills khi đổi nghề"""
    print("\n" + "=" * 70)
    print("TEST: GIỮ SKILLS KHI ĐỔI NGHỀ")
    print("=" * 70)
    
    wallet = CurrencyWallet(gold=10000, magic_stone=1000)
    skill_manager = SkillManager()
    
    # Học jobless skills
    print("\n【HỌC JOBLESS SKILLS】")
    skill_manager.unlock_skill("stance_attack", wallet)
    skill_manager.unlock_skill("stance_defend", wallet)
    skill_manager.unlock_skill("stance_parry", wallet)
    
    # Học trainee warrior skills
    print("\n【TRAINEE WARRIOR】")
    skill_manager.unlock_skill("strikes", wallet)
    skill_manager.unlock_skill("double_strikes", wallet)
    skill_manager.unlock_skill("focus", wallet)
    
    print(f"\nUnlocked skills: {len(skill_manager.unlocked_skills)}")
    print(skill_manager.display_skills(CharacterClass.TRAINEE_WARRIOR))
    
    # Đổi sang trainee mage
    print("\n【ĐỔI SANG TRAINEE MAGE】")
    print("Skills available khi chuyển sang Trainee Mage:")
    print(skill_manager.display_skills(CharacterClass.TRAINEE_MAGE))
    
    # Học thêm mage skills
    print("\n【HỌC TRAINEE MAGE SKILLS】")
    skill_manager.unlock_skill("energy_ball", wallet)
    skill_manager.unlock_skill("fire_ball", wallet)
    skill_manager.unlock_skill("meditation", wallet)
    
    print(f"\nUnlocked skills: {len(skill_manager.unlocked_skills)}")
    print(skill_manager.display_skills(CharacterClass.TRAINEE_MAGE))
    
    # Đổi lại warrior
    print("\n【ĐỔI LẠI TRAINEE WARRIOR】")
    print("Skills available khi chuyển lại Trainee Warrior:")
    print(skill_manager.display_skills(CharacterClass.TRAINEE_WARRIOR))
    
    # Gỡ một skill
    print("\n【GỠ SKILL】")
    result = skill_manager.unequip_skill("focus")
    print(result['message'])
    
    print("\nSkills sau khi gỡ Focus:")
    print(skill_manager.display_skills(CharacterClass.TRAINEE_WARRIOR))
    
    # Trang bị lại
    print("\n【TRANG BỊ LẠI SKILL】")
    result = skill_manager.equip_skill("focus")
    print(result['message'])


if __name__ == "__main__":
    test_skill_learning()
    test_basic_combat()
    test_skill_combat()
    test_mage_skills()
    test_class_change_skill_retention()
