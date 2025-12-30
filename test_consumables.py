"""
Test consumable system: potions and foods
"""

from consumables import get_consumable_effects, apply_consumable, BuffType
from stats import CharacterStats


def test_healing_potions():
    print("=" * 60)
    print("HEALING POTIONS")
    print("=" * 60)
    
    character = CharacterStats()
    character.max_hp = 500
    character.hp = 50
    character.max_mp = 100
    character.mp = 20
    
    # Minor Healing: 50 + 8% of 500 = 50 + 40 = 90 heal, so 50+90=140
    result = apply_consumable("minor_healing_potion", character)
    print(f"Minor Healing Potion: {result['message']}")
    print(f"HP: 50 → {character.hp} (expected 140)")
    assert character.hp == 140
    
    # Lesser Healing: 250 + 12% = 250 + 60 = 310
    character.hp = 50
    result = apply_consumable("lesser_healing_potion", character)
    print(f"Lesser Healing Potion: {result['message']}")
    print(f"HP: 50 → {character.hp} (expected 360)")
    assert character.hp == 360
    
    print("✓ Healing potions OK\n")


def test_mana_potions():
    print("=" * 60)
    print("MANA POTIONS")
    print("=" * 60)
    
    character = CharacterStats()
    character.max_hp = 100
    character.hp = 100
    character.max_mp = 200
    character.mp = 10
    
    # Mana Potion: 750 + 16% = 750 + 32 = 782
    result = apply_consumable("mana_potion", character)
    print(f"Mana Potion: {result['message']}")
    print(f"MP: 10 → {character.mp} (expected 200, capped)")
    assert character.mp == 200  # Capped at max
    
    print("✓ Mana potions OK\n")


def test_rejuvenation_potions():
    print("=" * 60)
    print("REJUVENATION POTIONS")
    print("=" * 60)
    
    character = CharacterStats()
    character.max_hp = 500
    character.hp = 50
    character.max_mp = 200
    character.mp = 20
    
    # Rejuvenation: 450 + 12% HP, 450 + 12% MP
    # HP: 50 + 450 + 60 = 560, but capped at 500
    # MP: 20 + 450 + 24 = 494
    result = apply_consumable("rejuvenation_potion", character)
    print(f"Rejuvenation Potion: {result['message']}")
    print(f"HP: 50 → {character.hp} (expected 500, capped)")
    print(f"MP: 20 → {character.mp} (expected 200, capped)")
    assert character.hp == 500  # Capped at max
    assert character.mp == 200  # Capped at max
    
    print("✓ Rejuvenation potions OK\n")


def test_buff_potions():
    print("=" * 60)
    print("BUFF POTIONS")
    print("=" * 60)
    
    character = CharacterStats()
    
    # Treasure Finding
    result = apply_consumable("potion_of_treasure_finding", character)
    print(f"Treasure Finding: {result['message']}")
    assert hasattr(character, "active_buffs")
    assert "treasure_finding" in character.active_buffs
    assert character.active_buffs["treasure_finding"]["value"] == 0.20
    
    # Experience Boost
    result = apply_consumable("potion_of_experience", character)
    print(f"Experience Boost: {result['message']}")
    assert "experience_boost" in character.active_buffs
    
    print("✓ Buff potions OK\n")


def test_purification_potion():
    print("=" * 60)
    print("PURIFICATION POTION")
    print("=" * 60)
    
    character = CharacterStats()
    
    # Add some debuff/DoT effects
    from weapon_stats import ElementalEffect
    character.effects.apply(ElementalEffect.POISON, 3)
    character.effects.apply(ElementalEffect.FIRE, 2)
    
    # Add a buff from food
    apply_consumable("roasted_meat", character)
    
    print(f"Effects before: {len(character.effects.effects)} debuff/DoT effects")
    print(f"Buffs before: {len(character.active_buffs)} active buffs")
    assert len(character.effects.effects) > 0
    assert len(character.active_buffs) > 0
    
    # Use purification - should only clear debuffs, not buffs
    result = apply_consumable("purification_potion", character)
    print(f"Purification: {result['message']}")
    print(f"Effects after: {len(character.effects.effects)} debuff/DoT effects")
    print(f"Buffs after: {len(character.active_buffs)} active buffs")
    
    # Debuff/DoT should be cleared
    assert len(character.effects.effects) == 0
    # Buffs should remain
    assert len(character.active_buffs) > 0
    assert "damage_boost" in character.active_buffs
    
    print("✓ Purification potion OK (clears debuffs, preserves buffs)\n")


def test_food_buffs():
    print("=" * 60)
    print("FOOD BUFFS")
    print("=" * 60)
    
    character = CharacterStats()
    
    # Roasted Meat - +15% damage
    result = apply_consumable("roasted_meat", character)
    print(f"Roasted Meat: {result['message']}")
    assert "damage_boost" in character.active_buffs
    assert character.active_buffs["damage_boost"]["value"] == 0.15
    
    # Salad - multiple buffs
    result = apply_consumable("salad", character)
    print(f"Salad: {result['message']}")
    assert "def_res_boost" in character.active_buffs
    assert "speed_boost" in character.active_buffs
    
    print("✓ Food buffs OK\n")


if __name__ == "__main__":
    test_healing_potions()
    test_mana_potions()
    test_rejuvenation_potions()
    test_buff_potions()
    test_purification_potion()
    test_food_buffs()
    
    print("=" * 60)
    print("ALL CONSUMABLE TESTS PASSED ✓")
    print("=" * 60)
