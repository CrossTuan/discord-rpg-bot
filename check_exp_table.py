"""
Display EXP requirements for levels 1-50
"""
from character_progression import CharacterProgression


def main():
    print("=" * 70)
    print("EXP REQUIREMENTS: Level 1-50")
    print("=" * 70)
    print(f"{'Level':<8} {'EXP Needed':<15} {'Cumulative EXP':<20}")
    print("-" * 70)
    
    cumulative = 0
    for level in range(1, 51):
        exp_needed = CharacterProgression._calculate_exp_needed_for_level(level)
        cumulative += exp_needed
        print(f"{level:<8} {exp_needed:<15,} {cumulative:<20,}")
    
    print("=" * 70)
    print(f"Total EXP from level 1 to 50: {cumulative:,}")
    print("=" * 70)


if __name__ == "__main__":
    main()
