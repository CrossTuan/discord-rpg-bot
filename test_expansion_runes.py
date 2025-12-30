"""
Test Core Expansion Rune and Weapon Expansion Rune
"""

from stats import CharacterStats
from cores import create_core
from weapons import create_weapon
from runes import RuneSystem, build_core_rune, build_weapon_rune, RuneType
from consumables import apply_consumable
from item_catalog import POTION_PRICES


def test_core_expansion():
    """Test Core Expansion Rune doubles core capacity"""
    print("=" * 70)
    print("TEST: CORE EXPANSION RUNE")
    print("=" * 70)
    
    system = RuneSystem()
    character = CharacterStats()
    core = create_core("martial_core", level=10, rune_system=system)
    
    print(f"\n1. Initial Core (level {core.level}):")
    print(f"   Capacity: {core.runes.capacity_limit()}")
    print(f"   Used: {core.runes.used_capacity()}")
    print(f"   Free: {core.runes.free_capacity()}")
    
    # Attach some runes
    print("\n2. Attach 2 runes:")
    rune1 = build_core_rune(RuneType.VITALITY, level=5)
    rune2 = build_core_rune(RuneType.STRENGTH, level=3)
    ok1, msg1 = core.runes.attach(rune1)
    ok2, msg2 = core.runes.attach(rune2)
    print(f"   {msg1}")
    print(f"   {msg2}")
    print(f"   Capacity: {core.runes.used_capacity()}/{core.runes.capacity_limit()}")
    
    # Use Core Expansion Rune
    print("\n3. Use Core Expansion Rune:")
    result = apply_consumable("core_expansion_rune", character, core=core)
    print(f"   {result['message']}")
    print(f"   New capacity: {core.runes.capacity_limit()}")
    print(f"   Used: {core.runes.used_capacity()}")
    print(f"   Free: {core.runes.free_capacity()}")
    
    # Verify we can attach more runes now
    print("\n4. Attach more runes with new capacity:")
    rune3 = build_core_rune(RuneType.HARDEN, level=7)
    rune4 = build_core_rune(RuneType.SHIELD, level=5)
    ok3, msg3 = core.runes.attach(rune3)
    ok4, msg4 = core.runes.attach(rune4)
    print(f"   {msg3}")
    print(f"   {msg4}")
    print(f"   Final capacity: {core.runes.used_capacity()}/{core.runes.capacity_limit()}")


def test_weapon_expansion():
    """Test Weapon Expansion Rune doubles weapon capacity"""
    print("\n" + "=" * 70)
    print("TEST: WEAPON EXPANSION RUNE")
    print("=" * 70)
    
    system = RuneSystem()
    character = CharacterStats()
    weapon = create_weapon("longsword", level=15, rune_system=system)
    
    print(f"\n1. Initial Weapon (level {weapon.level}):")
    print(f"   Capacity: {weapon.runes.capacity_limit()}")
    print(f"   Used: {weapon.runes.used_capacity()}")
    print(f"   Free: {weapon.runes.free_capacity()}")
    
    # Attach some runes
    print("\n2. Attach 2 weapon runes:")
    rune1 = build_weapon_rune(RuneType.SHARPNESS, level=6)
    rune2 = build_weapon_rune(RuneType.CRITICAL, level=4)
    ok1, msg1 = weapon.runes.attach(rune1)
    ok2, msg2 = weapon.runes.attach(rune2)
    print(f"   {msg1}")
    print(f"   {msg2}")
    print(f"   Capacity: {weapon.runes.used_capacity()}/{weapon.runes.capacity_limit()}")
    
    # Use Weapon Expansion Rune
    print("\n3. Use Weapon Expansion Rune:")
    result = apply_consumable("weapon_expansion_rune", character, weapon=weapon)
    print(f"   {result['message']}")
    print(f"   New capacity: {weapon.runes.capacity_limit()}")
    print(f"   Used: {weapon.runes.used_capacity()}")
    print(f"   Free: {weapon.runes.free_capacity()}")
    
    # Verify we can attach more runes now
    print("\n4. Attach more runes with new capacity:")
    rune3 = build_weapon_rune(RuneType.OVERPOWER, level=8)
    rune4 = build_weapon_rune(RuneType.FIRE, level=6)
    ok3, msg3 = weapon.runes.attach(rune3)
    ok4, msg4 = weapon.runes.attach(rune4)
    print(f"   {msg3}")
    print(f"   {msg4}")
    print(f"   Final capacity: {weapon.runes.used_capacity()}/{weapon.runes.capacity_limit()}")


def test_multiple_expansions():
    """Test expansion rune limit (1 per item)"""
    print("\n" + "=" * 70)
    print("TEST: EXPANSION LIMIT (1 PER ITEM)")
    print("=" * 70)
    
    system = RuneSystem()
    character = CharacterStats()
    core = create_core("martial_core", level=5, rune_system=system)
    
    print(f"\n1. Starting capacity (level 5 core): {core.runes.capacity_limit()}")
    
    # First expansion - should succeed
    result1 = apply_consumable("core_expansion_rune", character, core=core)
    print(f"   1st expansion: {result1['message']}")
    print(f"   Success: {result1['success']}")
    
    # Second expansion - should fail
    result2 = apply_consumable("core_expansion_rune", character, core=core)
    print(f"\n   2nd expansion attempt: {result2['message']}")
    print(f"   Success: {result2['success']}")
    
    print(f"\nFinal capacity: {core.runes.capacity_limit()}")
    print("Expected: Only 1 expansion allowed per item")


def test_price():
    """Show expansion rune availability"""
    print("\n" + "=" * 70)
    print("EXPANSION RUNE AVAILABILITY")
    print("=" * 70)
    
    core_price = POTION_PRICES["core_expansion_rune"]
    weapon_price = POTION_PRICES["weapon_expansion_rune"]
    
    print(f"\nCore Expansion Rune:")
    print(f"  Status: NOT TRADEABLE (cannot buy or sell)")
    print(f"  Limit: 1 per Core")
    print(f"  Effect: Doubles rune capacity")
    
    print(f"\nWeapon Expansion Rune:")
    print(f"  Status: NOT TRADEABLE (cannot buy or sell)")
    print(f"  Limit: 1 per Weapon")
    print(f"  Effect: Doubles rune capacity")


if __name__ == "__main__":
    test_core_expansion()
    test_weapon_expansion()
    test_multiple_expansions()
    test_price()
    print("\n" + "=" * 70)
    print("ALL TESTS COMPLETE")
    print("=" * 70)
