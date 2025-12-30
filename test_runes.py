from runes import RuneSystem, ItemRunes, build_core_rune, build_weapon_rune, RuneType
from currencies import CurrencyWallet
from equipment import EquipmentType
from stats import CharacterStats
from weapon_stats import WeaponStats


def demo_core_capacity():
    wallet = CurrencyWallet(gold=0, magic_stone=10000)
    system = RuneSystem()
    # Unlock baseline 5
    system.notify_item_level(5)
    core_runes = ItemRunes(item_type=EquipmentType.CORE, item_level=1, system=system)
    print("Capacity limit:", core_runes.capacity_limit())  # expect 5
    # Attach Vitality lv0 (cost 2)
    vit = build_core_rune(RuneType.VITALITY, level=0)
    ok, msg = core_runes.attach(vit)
    print("Attach Vitality:", ok, msg)
    # Upgrade Vitality to lv2 (costs 10 then 20 stones)
    print("Wallet:", wallet.info())
    ok, msg = core_runes.upgrade(0, wallet)
    print("Upgrade to lv1:", ok, msg, "Wallet:", wallet.info())
    ok, msg = core_runes.upgrade(0, wallet)
    print("Upgrade to lv2:", ok, msg, "Wallet:", wallet.info())


def demo_apply_core_to_character():
    system = RuneSystem()
    character = CharacterStats()
    core_runes = ItemRunes(item_type=EquipmentType.CORE, item_level=10, system=system)
    # Attach mix of core runes
    core_runes.attach(build_core_rune(RuneType.VITALITY, 2))
    core_runes.attach(build_core_rune(RuneType.HARDEN, 1))
    core_runes.attach(build_core_rune(RuneType.MANA_CIRCLE, 3))
    from runes import apply_core_runes_to_character
    report = apply_core_runes_to_character(character, core_runes)
    print("Applied core runes:", report)
    print("Character:", character.get_stat_info())


def demo_weapon_apply():
    system = RuneSystem()
    weapon_stats = WeaponStats(attack=100, slash=20, impact=10, pierce=10, fire=5, poison=0, electric=0, frost=0)
    weapon_runes = ItemRunes(item_type=EquipmentType.CORE, item_level=20, system=system)
    # Attach weapon runes (use ItemType CORE for convenience here)
    weapon_runes.attach(build_weapon_rune(RuneType.SHARPNESS, 3))
    weapon_runes.attach(build_weapon_rune(RuneType.CRITICAL, 2))
    from runes import apply_weapon_runes_to_weapon
    report = apply_weapon_runes_to_weapon(weapon_stats, weapon_runes)
    print("Applied weapon runes:", report)
    print("Weapon attack:", weapon_stats.attack, "crit:", weapon_stats.crit_chance, "cd:", weapon_stats.crit_damage)


if __name__ == "__main__":
    demo_core_capacity()
    demo_apply_core_to_character()
    demo_weapon_apply()
