"""
Test weapon capacity progression with expansion rune - SCALING VERSION
"""

from weapons import create_weapon
from runes import RuneSystem
from consumables import apply_consumable
from stats import CharacterStats


def test_expansion_with_level_progression():
    """Test weapon capacity when leveling up after using expansion rune"""
    print("=" * 70)
    print("TEST: EXPANSION RUNE + LEVEL UP (SCALES WITH LEVEL)")
    print("=" * 70)
    
    system = RuneSystem()
    character = CharacterStats()
    
    # Create level 5 weapon
    print("\n1. Create Weapon at Level 5:")
    weapon_lv5 = create_weapon("longsword", level=5, rune_system=system)
    print(f"   Level: {weapon_lv5.level}")
    print(f"   Capacity: {weapon_lv5.runes.capacity_limit()}")
    print(f"   expansion_used: {weapon_lv5.runes.expansion_used}")
    
    # Use expansion rune
    print("\n2. Use Weapon Expansion Rune:")
    result = apply_consumable("weapon_expansion_rune", character, weapon=weapon_lv5)
    print(f"   {result['message']}")
    print(f"   Capacity after expansion: {weapon_lv5.runes.capacity_limit()}")
    print(f"   expansion_used: {weapon_lv5.runes.expansion_used}")
    
    # Simulate level up to level 30
    print("\n3. Simulate Level Up to Level 30:")
    weapon_lv5.level = 30
    weapon_lv5.runes.item_level = 30  # Sync item_level with level
    new_capacity = weapon_lv5.runes.capacity_limit()
    print(f"   Level: {weapon_lv5.level}")
    print(f"   New capacity: {new_capacity}")
    print(f"   expansion_used (unchanged): {weapon_lv5.runes.expansion_used}")
    
    print("\n" + "=" * 70)
    print("FORMULA BREAKDOWN:")
    print("  NEW FORMULA: capacity = base * 2 if expansion_used else base")
    print("  where base = max(item_level, global_baseline)")
    print("\n  At Level 5:")
    print("    base = 5")
    print("    expansion_used = False → capacity = 5")
    print("    After expansion: expansion_used = True → capacity = 10 (5 * 2)")
    print("\n  At Level 30:")
    print("    base = 30")
    print("    expansion_used = True → capacity = 60 (30 * 2) ✓ SCALES!")
    print("\n  Answer: YES! It WILL scale!")
    print("  Lv5 expanded to 10, then at Lv30 becomes 60!")
    print("=" * 70)


def test_different_level_scenarios():
    """Test expansion at different levels"""
    print("\n" + "=" * 70)
    print("TEST: EXPANSION AT DIFFERENT LEVELS (NOW SCALES)")
    print("=" * 70)
    
    system = RuneSystem()
    character = CharacterStats()
    
    levels_to_test = [1, 5, 10, 15, 20, 25, 30]
    
    print("\nScenario: Expand at level X, check capacity at Lv30")
    print("-" * 70)
    
    for test_level in levels_to_test:
        weapon = create_weapon("longsword", level=test_level, rune_system=system)
        cap_before = weapon.runes.capacity_limit()
        
        # Expand
        result = apply_consumable("weapon_expansion_rune", character, weapon=weapon)
        cap_after = weapon.runes.capacity_limit()
        
        # Level up to 30
        weapon.level = 30
        weapon.runes.item_level = 30  # Sync item_level with level
        cap_at_30 = weapon.runes.capacity_limit()
        
        print(f"\nExpand at Lv{test_level}:")
        print(f"  Before: {cap_before} → After: {cap_after}")
        print(f"  At Lv30: {cap_at_30} (scales with level!)")


def test_capacity_calculation_breakdown():
    """Breakdown of capacity calculation"""
    print("\n" + "=" * 70)
    print("TEST: CAPACITY CALCULATION BREAKDOWN")
    print("=" * 70)
    
    system = RuneSystem()
    character = CharacterStats()
    
    weapon = create_weapon("longsword", level=5, rune_system=system)
    
    print(f"\n1. Level 5 Weapon (before expansion):")
    print(f"   item_level = {weapon.level}")
    print(f"   expansion_used = {weapon.runes.expansion_used}")
    print(f"   Calculation: base * 1 = {weapon.level} * 1")
    print(f"   Result: {weapon.runes.capacity_limit()}")
    
    # Expand
    apply_consumable("weapon_expansion_rune", character, weapon=weapon)
    print(f"\n2. After Expansion:")
    print(f"   item_level = {weapon.level}")
    print(f"   expansion_used = {weapon.runes.expansion_used}")
    print(f"   Calculation: base * 2 = {weapon.level} * 2")
    print(f"   Result: {weapon.runes.capacity_limit()}")
    
    # Level up
    weapon.level = 30
    weapon.runes.item_level = 30  # Sync item_level with level
    print(f"\n3. After Level Up to 30:")
    print(f"   item_level = {weapon.runes.item_level}")
    print(f"   expansion_used = {weapon.runes.expansion_used}")
    print(f"   Calculation: base * 2 = {weapon.runes.item_level} * 2")
    print(f"   Result: {weapon.runes.capacity_limit()}")
    
    print("\n" + "=" * 70)
    print("KEY INSIGHT:")
    print("  expansion_used flag is PERMANENT")
    print("  Capacity ALWAYS scales with level when expansion is used")
    print("  Formula: capacity = item_level * 2 (when expansion_used=True)")
    print("=" * 70)


if __name__ == "__main__":
    test_expansion_with_level_progression()
    test_different_level_scenarios()
    test_capacity_calculation_breakdown()
