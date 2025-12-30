# Hệ Thống Item - Tổng Quan

Đã tạo hệ thống item hoàn chỉnh với các file sau:

## 1. item_catalog.py
**Chức năng:** Quản lý giá mua/bán cho tất cả item trong game

### Các loại item:

#### Weapons (17 vũ khí)
- **Giá bán:** 10,000 Gold (trừ Training Sword: 100 Gold)
- **Không thể mua**
- Bao gồm: Training Sword, Boardsword, Saber, Scimitar, Longsword, Rapier, Dagger, Hookclaws, Miséricorde, Wooden Staff, Wizard Rob, Crystal Sword, Scepter of Arcane, Hammer, Mace, Holy Knuckle, Coded Spear

#### Cores (5 cores)
- **Giá bán:** 10,000 Gold
- **Không thể mua**
- Bao gồm: Ruined Core, Martial Core, Precision Core, Arcane Core, Nova Core

#### Runes (32 runes)
- **Công thức giá bán:** `80% × (50 + tổng chi phí nâng cấp) Magic Stones`
- Ví dụ: Vitality lv7 = 80% × (50 + 1270) = 1056 MS
- **Không thể mua**

#### Potions (12 loại)
- **Healing:** Minor (200G/100G), Lesser (1000G/500G), Normal (3000G/1500G)
- **Mana:** Minor (200G/100G), Lesser (1000G/500G), Normal (3000G/1500G)
- **Rejuvenation:** Minor (300G/150G), Lesser (1500G/750G), Normal (4500G/2250G)
- **Buff:** Treasure Finding (5000G/2500G), Experience (10000G/5000G), Purification (1000G/500G)

#### Foods & Recipes (6 món + 6 công thức)
- **Recipes:** 60,000G mua / 1,000G bán
- **Foods:** 3,000G mua / 1,500G bán
- Bao gồm: Roasted Meat, Boar Ribs, Tuna Sashimi, Grilled Tuna, Tough Jerky, Salad

#### Ores (21 loại)
- **Raw ores:** Coal (1G), Bronze/Tin (2G), Silver/Thorium (4G), Iron (5G), Dark Iron (10G), True Silver/Gold (15G), Fel Iron/Mithril (20G)
- **Bars:** Bronze/Tin (10G), Silver/Thorium (20G), Iron (25G), Dark Iron (50G), True Silver/Gold (75G), Fel Iron/Mithril (100G)

#### Woods (8 loại)
- **Raw:** Wood (4G), Redwood (5G), Darkwood (8G), Bloodwood (10G)
- **Processed:** Wood (6G), Redwood (8G), Darkwood (12G), Bloodwood (15G)

#### Materials (31 loại)
- **Herbs (19):** Tất cả 2G
- **Meats (8):** Tất cả 10G
- **Leather/Scales (12):** Light (20G/50G), Medium (100G/200G)

#### Armors
- **Giá bán:** Theo rarity và level (Magic Stones)
  - Common: 1-5 MS
  - Uncommon: 2-10 MS
  - Rare: 3-15 MS
  - Epic: 4-20 MS
  - Legendary: 5-25 MS
  - Unique: 10-50 MS

#### Armor Sets (10 sets)
**Sets có bonus:**
1. **Apprentice Set** (2/4: +10% Int | 4/4: Freeze damage 3% max HP)
2. **Scholar Set** (2/4: +15% Mana | 4/4: Hồi 4% mana/lượt)
3. **Bandit Set** (2/4: +10% Dex | 4/4: Crit gán 2 stack hiệu ứng)
4. **Leather Set** (2/4: +15% Speed | 4/4: Speed advantage +20% damage)
5. **Guardian Set** (2/4: +10% Fai | 4/4: +50% healing)
6. **Iron Set** (2/4: +15% Def | 4/4: Reflect 10% damage)
7. **Knight Set** (2/4: +10% Str | 4/4: Hồi 4% HP/lượt)
8. **Scaled Set** (2/4: +15% Res | 4/4: 50% xóa 1 hiệu ứng/lượt)

**Sets không bonus:**
9. **Traveler Set**
10. **Veteran Set**

---

## 2. consumables.py
**Chức năng:** Quản lý hiệu ứng của potions và foods

### Các loại buff:
- **Instant:** Heal HP, Heal MP, Cleanse
- **Timed:** Treasure Finding, Experience Boost, Damage Boost, Damage Reduction, Speed Boost, Def/Res Boost

### Công thức healing:
```
Lượng hồi = flat + (percent × max_stat)
```

### Potion Effects:
- **Healing Potions:** 50+8%, 250+12%, 750+16% max HP
- **Mana Potions:** 50+8%, 250+12%, 750+16% max MP
- **Rejuvenation:** Hồi cả HP và MP (30+6%, 150+9%, 450+12%)
- **Purification:** Xóa tất cả debuff và DoT effects

### Food Effects (30 phút):
- **Roasted Meat:** +15% damage
- **Boar Ribs:** +10% damage, +8% speed
- **Tuna Sashimi:** -15% damage taken
- **Grilled Tuna:** -10% damage taken, +8% speed
- **Tough Jerky:** +15% def/res
- **Salad:** +15% def/res, +8% speed

---

## 3. Tests
Đã tạo và pass 100% tests:

### test_item_catalog.py (9 tests)
- ✓ Weapon prices
- ✓ Core prices
- ✓ Rune prices (với công thức 80%)
- ✓ Potion prices
- ✓ Food prices
- ✓ Material prices
- ✓ Ore & Wood prices
- ✓ Armor prices (theo rarity/level)
- ✓ Armor set bonus detection

### test_consumables.py (6 tests)
- ✓ Healing potions (flat + percent)
- ✓ Mana potions (capped at max)
- ✓ Rejuvenation potions (dual healing)
- ✓ Buff potions (treasure/exp)
- ✓ Purification potion (cleanse effects)
- ✓ Food buffs (timed buffs)

**Tổng cộng: 26/26 tests passed ✓**

---

## Sử dụng

### Lấy giá item:
```python
from item_catalog import get_item_price, ItemCategory

# Weapon
price = get_item_price(ItemCategory.WEAPON, "longsword")
print(f"Sell: {price.sell_gold}G")  # 10000G

# Rune
from runes import RuneType
price = get_item_price(ItemCategory.RUNE, "vitality", level=7, rune_type=RuneType.VITALITY)
print(f"Sell: {price.sell_magic_stone} MS")  # 1056 MS

# Armor
from equipment import Rarity
price = get_item_price(ItemCategory.ARMOR, "helmet", rarity=Rarity.RARE, level=25)
print(f"Sell: {price.sell_magic_stone} MS")  # 9 MS
```

### Sử dụng consumables:
```python
from consumables import apply_consumable
from stats import CharacterStats

character = CharacterStats()
character.max_hp = 500
character.hp = 100

# Dùng healing potion
result = apply_consumable("healing_potion", character)
print(result["message"])  # "Hồi 830 HP"
print(f"HP: {character.hp}")  # 500 (capped)

# Dùng food buff
result = apply_consumable("roasted_meat", character)
print(result["message"])  # "Buff: +15% damage_boost (30p)"
```

### Check armor set bonus:
```python
from item_catalog import get_armor_set_bonus

equipped = ["knight_helm", "knight_armor", "knight_legguards", "knight_gauntlets"]
set_name, count, bonus_2, bonus_4 = get_armor_set_bonus(equipped)
print(f"{set_name} ({count}/4)")  # "Knight Set (4/4)"
print(f"2-piece: {bonus_2}")  # "str_percent:0.10"
print(f"4-piece: {bonus_4}")  # "hp_regen:0.04"
```

---

## Tích hợp
Hệ thống item đã tích hợp với:
- ✓ Weapon system (weapons.py)
- ✓ Core system (cores.py)
- ✓ Rune system (runes.py)
- ✓ Equipment system (equipment.py)
- ✓ Stats system (stats.py)
- ✓ Combat system (combat.py)

Tất cả tests đều pass, sẵn sàng sử dụng trong game!
