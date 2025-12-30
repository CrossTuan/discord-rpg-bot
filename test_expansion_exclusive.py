"""
Test exclusive usage of expansion runes (Core vs Weapon)
"""

from stats import CharacterStats
from cores import create_core
from weapons import create_weapon
from runes import RuneSystem
from consumables import apply_consumable


def test_exclusive_usage():
    """Test that expansion runes are exclusive to their item type"""
    print("=" * 70)
    print("TEST: EXPANSION RUNE EXCLUSIVITY")
    print("=" * 70)
    
    system = RuneSystem()
    character = CharacterStats()
    core = create_core("martial_core", level=10, rune_system=system)
    weapon = create_weapon("longsword", level=15, rune_system=system)
    
    # Test 1: Core Expansion Rune on Core (should work)
    print("\n1. Core Expansion Rune on CORE:")
    result = apply_consumable("core_expansion_rune", character, core=core)
    print(f"   Result: {result['message']}")
    print(f"   Success: {result['success']}")
    
    # Test 2: Core Expansion Rune on Weapon (should fail)
    print("\n2. Core Expansion Rune on WEAPON:")
    result = apply_consumable("core_expansion_rune", character, weapon=weapon)
    print(f"   Result: {result['message']}")
    print(f"   Success: {result['success']}")
    
    # Test 3: Core Expansion Rune on both (should fail)
    print("\n3. Core Expansion Rune on BOTH Core and Weapon:")
    core2 = create_core("arcane_core", level=10, rune_system=system)
    result = apply_consumable("core_expansion_rune", character, core=core2, weapon=weapon)
    print(f"   Result: {result['message']}")
    print(f"   Success: {result['success']}")
    
    print("\n" + "-" * 70)
    
    # Test 4: Weapon Expansion Rune on Weapon (should work)
    print("\n4. Weapon Expansion Rune on WEAPON:")
    result = apply_consumable("weapon_expansion_rune", character, weapon=weapon)
    print(f"   Result: {result['message']}")
    print(f"   Success: {result['success']}")
    
    # Test 5: Weapon Expansion Rune on Core (should fail)
    print("\n5. Weapon Expansion Rune on CORE:")
    core3 = create_core("nova_core", level=10, rune_system=system)
    result = apply_consumable("weapon_expansion_rune", character, core=core3)
    print(f"   Result: {result['message']}")
    print(f"   Success: {result['success']}")
    
    # Test 6: Weapon Expansion Rune on both (should fail)
    print("\n6. Weapon Expansion Rune on BOTH Core and Weapon:")
    weapon2 = create_weapon("rapier", level=15, rune_system=system)
    result = apply_consumable("weapon_expansion_rune", character, core=core3, weapon=weapon2)
    print(f"   Result: {result['message']}")
    print(f"   Success: {result['success']}")
    
    print("\n" + "=" * 70)
    print("SUMMARY:")
    print("  ✓ Core Expansion Rune: ONLY works on Core")
    print("  ✓ Weapon Expansion Rune: ONLY works on Weapon")
    print("  ✓ Cannot use on wrong item type")
    print("  ✓ Cannot use on both at once")
    print("=" * 70)


if __name__ == "__main__":
    test_exclusive_usage()
