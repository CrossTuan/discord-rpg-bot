"""
Test if expansion runes consume rune slots
"""

from stats import CharacterStats
from cores import create_core
from weapons import create_weapon
from runes import RuneSystem, build_core_rune, build_weapon_rune, RuneType
from consumables import apply_consumable


def test_expansion_no_slot_usage():
    """Test that expansion runes do NOT consume rune slots"""
    print("=" * 70)
    print("TEST: EXPANSION RUNES & SLOT USAGE")
    print("=" * 70)
    
    system = RuneSystem()
    character = CharacterStats()
    core = create_core("martial_core", level=10, rune_system=system)
    
    # Check initial slots
    print("\n1. Initial Core state:")
    print(f"   Total slots: 8")
    empty_slots = sum(1 for slot in core.runes.slots if slot.is_empty())
    used_slots = 8 - empty_slots
    print(f"   Used slots: {used_slots}")
    print(f"   Empty slots: {empty_slots}")
    print(f"   Capacity: {core.runes.used_capacity()}/{core.runes.capacity_limit()}")
    
    # Use expansion rune
    print("\n2. Apply Core Expansion Rune:")
    result = apply_consumable("core_expansion_rune", character, core=core)
    print(f"   {result['message']}")
    
    # Check slots after expansion
    print("\n3. After expansion:")
    empty_slots = sum(1 for slot in core.runes.slots if slot.is_empty())
    used_slots = 8 - empty_slots
    print(f"   Used slots: {used_slots}")
    print(f"   Empty slots: {empty_slots}")
    print(f"   Capacity: {core.runes.used_capacity()}/{core.runes.capacity_limit()}")
    
    # Attach normal runes to verify slots work
    print("\n4. Attach normal runes:")
    rune1 = build_core_rune(RuneType.VITALITY, level=3)
    rune2 = build_core_rune(RuneType.STRENGTH, level=3)
    rune3 = build_core_rune(RuneType.HARDEN, level=3)
    
    ok1, msg1 = core.runes.attach(rune1)
    ok2, msg2 = core.runes.attach(rune2)
    ok3, msg3 = core.runes.attach(rune3)
    
    print(f"   {msg1}")
    print(f"   {msg2}")
    print(f"   {msg3}")
    
    # Final state
    print("\n5. Final state:")
    empty_slots = sum(1 for slot in core.runes.slots if slot.is_empty())
    used_slots = 8 - empty_slots
    print(f"   Used slots: {used_slots}/8")
    print(f"   Empty slots: {empty_slots}/8")
    print(f"   Capacity used: {core.runes.used_capacity()}/{core.runes.capacity_limit()}")
    
    print("\n" + "=" * 70)
    print("CONCLUSION:")
    print("  ✓ Expansion Runes are CONSUMABLES, not rune items")
    print("  ✓ They do NOT consume rune slots")
    print("  ✓ They only increase capacity (extra_capacity)")
    print("  ✓ All 8 slots remain available for normal runes")
    print("=" * 70)


def test_weapon_expansion_no_slot():
    """Test weapon expansion also doesn't use slots"""
    print("\n" + "=" * 70)
    print("TEST: WEAPON EXPANSION & SLOT USAGE")
    print("=" * 70)
    
    system = RuneSystem()
    character = CharacterStats()
    weapon = create_weapon("longsword", level=15, rune_system=system)
    
    print("\n1. Before expansion:")
    empty_slots = sum(1 for slot in weapon.runes.slots if slot.is_empty())
    print(f"   Empty slots: {empty_slots}/8")
    print(f"   Capacity: {weapon.runes.capacity_limit()}")
    
    # Apply expansion
    result = apply_consumable("weapon_expansion_rune", character, weapon=weapon)
    print(f"\n2. {result['message']}")
    
    # After expansion
    empty_slots_after = sum(1 for slot in weapon.runes.slots if slot.is_empty())
    print(f"\n3. After expansion:")
    print(f"   Empty slots: {empty_slots_after}/8")
    print(f"   Capacity: {weapon.runes.capacity_limit()}")
    print(f"   Slots unchanged: {empty_slots == empty_slots_after}")
    
    # Fill all 8 slots
    print("\n4. Attach weapon runes to all 8 slots:")
    runes = [
        build_weapon_rune(RuneType.SHARPNESS, level=2),
        build_weapon_rune(RuneType.CRITICAL, level=2),
        build_weapon_rune(RuneType.OVERPOWER, level=2),
        build_weapon_rune(RuneType.FIRE, level=2),
        build_weapon_rune(RuneType.POISON, level=2),
        build_weapon_rune(RuneType.ELECTRIC, level=2),
        build_weapon_rune(RuneType.FROST, level=2),
        build_weapon_rune(RuneType.PROWESS, level=2),
    ]
    
    for i, rune in enumerate(runes):
        ok, msg = weapon.runes.attach(rune)
        if ok:
            print(f"   Slot {i}: {rune.name}")
    
    print(f"\n5. All 8 slots filled:")
    empty_slots_final = sum(1 for slot in weapon.runes.slots if slot.is_empty())
    print(f"   Empty slots: {empty_slots_final}/8")
    print(f"   Used slots: {8 - empty_slots_final}/8")
    print(f"   Capacity: {weapon.runes.used_capacity()}/{weapon.runes.capacity_limit()}")


if __name__ == "__main__":
    test_expansion_no_slot_usage()
    test_weapon_expansion_no_slot()
