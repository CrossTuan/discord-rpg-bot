"""
Display MAX HP for Vigor stats from 1-100 points
Formula: HP = base_hp + (vigor * 5) * (1 + vigor * 0.05)
"""


def calculate_max_hp(base_hp: int, vigor: int) -> int:
    """
    Calculate max HP based on vigor stat.
    
    Formula from character_progression.py:
    1. Add flat HP: base_hp + (vigor * 5)
    2. Apply percent multiplier: result * (1 + vigor * 0.05)
    """
    hp_after_flat = base_hp + (vigor * 5)
    max_hp = int(hp_after_flat * (1 + vigor * 0.05))
    return max_hp


def main():
    base_hp = 100  # Default base HP from CharacterStats
    
    print("=" * 80)
    print("MAX HP BY VIGOR: 1-100 points (Base HP: 100)")
    print("=" * 80)
    print(f"{'Vigor':<10} {'Flat Bonus':<15} {'After Flat':<15} {'Percent':<15} {'Final HP':<15}")
    print("-" * 80)
    
    milestones = [1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 
                  55, 60, 65, 70, 75, 80, 85, 90, 95, 100]
    
    for vigor in milestones:
        flat_bonus = vigor * 5
        after_flat = base_hp + flat_bonus
        percent_mult = 1 + vigor * 0.05
        final_hp = calculate_max_hp(base_hp, vigor)
        
        print(f"{vigor:<10} {flat_bonus:<15} {after_flat:<15} "
              f"{percent_mult:.2f}x{'':<10} {final_hp:<15,}")
    
    print("=" * 80)
    print("\nFormula Breakdown:")
    print("  1. Flat bonus: vigor × 5")
    print("  2. After flat: base_hp + flat_bonus")
    print("  3. Percent multiplier: 1 + (vigor × 0.05)")
    print("  4. Final HP: after_flat × percent_multiplier (rounded down)")
    print("\nExample (Vigor 20):")
    print("  Flat: 20 × 5 = 100")
    print("  After flat: 100 + 100 = 200")
    print("  Multiplier: 1 + (20 × 0.05) = 1 + 1.0 = 2.0x")
    print("  Final HP: 200 × 2.0 = 400")
    print("=" * 80)


if __name__ == "__main__":
    main()
