from equipment import *
import random

rarities = [
    (Rarity.COMMON, 'COMMON'),
    (Rarity.UNCOMMON, 'UNCOMMON'),
    (Rarity.RARE, 'RARE'),
    (Rarity.EPIC, 'EPIC'),
    (Rarity.LEGENDARY, 'LEGENDARY')
]

for rarity, name in rarities:
    print(f'\n{"="*60}')
    print(f'  {name} CHEST LEVEL 40')
    print(f'{"="*60}\n')
    
    for i in range(1, 3):
        chest = Equipment(
            equipment_type=EquipmentType.CHEST,
            rarity=rarity,
            level=40,
            rng=random.Random()
        )
        chest.generate_bonuses()
        print(f'--- Sample {i} ---')
        print(chest)
        print()
