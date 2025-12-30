from combat import *

# Test shield regen
mage_stats = CombatStats(
    max_hp=300, current_hp=300,
    max_mana=30, current_mana=30,
    physical_attack=30, magic_attack=100, defense=15,
    temporary_shield=100, max_shield=100
)

mage = Combatant(
    combatant_id='player_1', name='Mage',
    is_player=True, stats=mage_stats, position=0
)

enemy = create_simple_enemy('Goblin', level=3, position=0)

print("=" * 70)
print("TEST SHIELD REGEN")
print("=" * 70)

print(f"\n✨ Initial Mage Shield: {mage.stats.temporary_shield}/{mage.stats.max_shield}")
print(f"✨ Initial Enemy Shield: {enemy.stats.temporary_shield}/{enemy.stats.max_shield}")

# Simulate shield damage
print("\n【Simulate combat damage】")
mage.stats.temporary_shield = 50
enemy.stats.temporary_shield = 30

print(f"Mage Shield after damage: {mage.stats.temporary_shield}/{mage.stats.max_shield}")
print(f"Enemy Shield after damage: {enemy.stats.temporary_shield}/{enemy.stats.max_shield}")

# Turn end - shield regen
print("\n【TURN END - Shield Regen】")
print("\nMage turn end:")
messages = mage.process_turn_end()
for msg in messages:
    print(f"  {msg}")

print("\nEnemy turn end:")
messages = enemy.process_turn_end()
for msg in messages:
    print(f"  {msg}")

print(f"\nFinal Mage Shield: {mage.stats.temporary_shield}/{mage.stats.max_shield}")
print(f"Final Enemy Shield: {enemy.stats.temporary_shield}/{enemy.stats.max_shield}")

# Test multiple turns
print("\n" + "=" * 70)
print("TEST MULTIPLE TURNS (Shield Regen Each Turn)")
print("=" * 70)

mage.stats.temporary_shield = 10  # Chỉ còn 10/100
print(f"\nTurn 1 Start: Shield = {mage.stats.temporary_shield}/{mage.stats.max_shield}")

for turn in range(2, 5):
    messages = mage.process_turn_end()
    for msg in messages:
        print(f"  {msg}")
    print(f"Turn {turn} Start: Shield = {mage.stats.temporary_shield}/{mage.stats.max_shield}")
