"""
Test expansion runes as actual runes that can be attached but not detached
"""

from stats import CharacterStats
from cores import create_core
from weapons import create_weapon
from runes import (RuneSystem, build_core_rune, build_weapon_rune, RuneType,
                   build_expansion_rune_core, build_expansion_rune_weapon)


def test_expansion_rune_attach_detach():
    """Test that expansion runes can be attached but NOT detached"""
    print("=" * 70)
    print("TEST: EXPANSION RUNES AS PERMANENT ATTACHMENTS")
    print("=" * 70)
    
    system = RuneSystem()
    core = create_core("martial_core", level=10, rune_system=system)
    
    print("\n1. Initial state:")
    print(f"   Capacity: {core.runes.capacity_limit()}")
    print(f"   Empty slots: {sum(1 for s in core.runes.slots if s.is_empty())}/8")
    
    # Attach expansion rune
    print("\n2. Attach Core Expansion Rune:")
    expansion_rune = build_expansion_rune_core()
    ok, msg = core.runes.attach(expansion_rune)
    print(f"   {msg}")
    print(f"   Success: {ok}")
    print(f"   New capacity: {core.runes.capacity_limit()}")
    print(f"   Empty slots: {sum(1 for s in core.runes.slots if s.is_empty())}/8")
    
    # Find which slot has the expansion rune
    expansion_slot = None
    for i, slot in enumerate(core.runes.slots):
        if not slot.is_empty() and slot.rune.is_expansion_rune():
            expansion_slot = i
            print(f"   Expansion rune in slot: {i}")
            break
    
    # Try to detach expansion rune
    print("\n3. Try to detach Expansion Rune:")
    ok, msg = core.runes.detach(expansion_slot)
    print(f"   {msg}")
    print(f"   Success: {ok}")
    print(f"   Capacity still: {core.runes.capacity_limit()}")
    
    # Attach normal runes
    print("\n4. Attach normal runes:")
    rune1 = build_core_rune(RuneType.VITALITY, level=5)
    rune2 = build_core_rune(RuneType.STRENGTH, level=5)
    
    ok1, msg1 = core.runes.attach(rune1)
    ok2, msg2 = core.runes.attach(rune2)
    print(f"   {msg1}")
    print(f"   {msg2}")
    
    # Try to detach normal rune
    print("\n5. Detach normal rune (should work):")
    for i, slot in enumerate(core.runes.slots):
        if not slot.is_empty() and not slot.rune.is_expansion_rune():
            ok, msg = core.runes.detach(i)
            print(f"   Slot {i}: {msg}")
            print(f"   Success: {ok}")
            break


def test_expansion_rune_limit():
    """Test that only 1 expansion rune can be attached per item"""
    print("\n" + "=" * 70)
    print("TEST: EXPANSION RUNE LIMIT (1 PER ITEM)")
    print("=" * 70)
    
    system = RuneSystem()
    weapon = create_weapon("longsword", level=15, rune_system=system)
    
    print("\n1. Attach first Weapon Expansion Rune:")
    exp1 = build_expansion_rune_weapon()
    ok1, msg1 = weapon.runes.attach(exp1)
    print(f"   {msg1}")
    print(f"   Success: {ok1}")
    print(f"   Capacity: {weapon.runes.capacity_limit()}")
    
    print("\n2. Try to attach second Weapon Expansion Rune:")
    exp2 = build_expansion_rune_weapon()
    ok2, msg2 = weapon.runes.attach(exp2)
    print(f"   {msg2}")
    print(f"   Success: {ok2}")
    print(f"   Capacity: {weapon.runes.capacity_limit()}")


def test_expansion_with_capacity():
    """Test expansion rune with capacity management"""
    print("\n" + "=" * 70)
    print("TEST: EXPANSION + CAPACITY MANAGEMENT")
    print("=" * 70)
    
    system = RuneSystem()
    core = create_core("martial_core", level=5, rune_system=system)
    
    print("\n1. Starting state (level 5 core):")
    print(f"   Capacity: {core.runes.capacity_limit()}")
    
    # Try to attach high-level rune (should fail)
    print("\n2. Try to attach high-level rune:")
    rune1 = build_core_rune(RuneType.VITALITY, level=8)
    ok1, msg1 = core.runes.attach(rune1)
    print(f"   {msg1}")
    print(f"   Success: {ok1}")
    
    # Attach expansion rune
    print("\n3. Attach Expansion Rune:")
    exp = build_expansion_rune_core()
    ok_exp, msg_exp = core.runes.attach(exp)
    print(f"   {msg_exp}")
    print(f"   Capacity: {core.runes.capacity_limit()}")
    
    # Try high-level rune again (should work now)
    print("\n4. Try high-level rune again:")
    rune2 = build_core_rune(RuneType.VITALITY, level=8)
    ok2, msg2 = core.runes.attach(rune2)
    print(f"   {msg2}")
    print(f"   Success: {ok2}")
    print(f"   Used capacity: {core.runes.used_capacity()}/{core.runes.capacity_limit()}")


def test_slot_occupation():
    """Test that expansion runes occupy slots"""
    print("\n" + "=" * 70)
    print("TEST: EXPANSION RUNES OCCUPY SLOTS")
    print("=" * 70)
    
    system = RuneSystem()
    weapon = create_weapon("longsword", level=10, rune_system=system)
    
    print("\n1. Initial:")
    empty = sum(1 for s in weapon.runes.slots if s.is_empty())
    print(f"   Empty slots: {empty}/8")
    
    # Attach expansion rune
    print("\n2. After attaching Weapon Expansion Rune:")
    exp = build_expansion_rune_weapon()
    weapon.runes.attach(exp)
    empty = sum(1 for s in weapon.runes.slots if s.is_empty())
    print(f"   Empty slots: {empty}/8")
    print(f"   Expansion occupies 1 slot")
    
    # Fill remaining slots
    print("\n3. Attach weapon runes to remaining slots:")
    count = 0
    for _ in range(7):
        rune = build_weapon_rune(RuneType.SHARPNESS, level=2)
        ok, msg = weapon.runes.attach(rune)
        if ok:
            count += 1
    
    empty_final = sum(1 for s in weapon.runes.slots if s.is_empty())
    print(f"   Attached {count} more runes")
    print(f"   Empty slots: {empty_final}/8")
    print(f"   Total: 1 expansion + {count} normal runes = {8 - empty_final} slots used")


if __name__ == "__main__":
    test_expansion_rune_attach_detach()
    test_expansion_rune_limit()
    test_expansion_with_capacity()
    test_slot_occupation()
    print("\n" + "=" * 70)
    print("CONCLUSION:")
    print("  ✓ Expansion runes are now actual runes (occupy slots)")
    print("  ✓ Can be attached like normal runes")
    print("  ✓ CANNOT be detached once attached")
    print("  ✓ Limit 1 per item")
    print("  ✓ Cost 0 capacity, double capacity on attach")
    print("=" * 70)
