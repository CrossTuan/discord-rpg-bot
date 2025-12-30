# HỆ THỐNG TÚI ĐỒ (INVENTORY SYSTEM)

## 📦 TỔNG QUAN

Hệ thống túi đồ với **8 hạng mục** để quản lý tất cả items trong game:

| Hạng mục | Mô tả | Giới hạn | Stackable |
|----------|-------|----------|-----------|
| 🗡️ **Vũ khí** | Các loại vũ khí (Sword, Bow, Staff, etc.) | 50 | ❌ |
| 💎 **Core** | Core với bonus stats | 50 | ❌ |
| ✨ **Runes** | Rune nâng cấp vũ khí/core | 999 | ✅ |
| 🛡️ **Giáp** | Mũ, Thân, Tay, Chân | 50 | ❌ |
| 🌿 **Nguyên liệu** | Da, Vải, Thịt, Cá, Thảo dược | 999 | ✅ |
| ⛏️ **Quặng** | Quặng từ đào đá | 999 | ✅ |
| 🪵 **Gỗ** | Gỗ từ chặt cây | 999 | ✅ |
| 💰 **Tiền tệ** | Gold và Magic Stone | ∞ | ✅ |

---

## 🎮 CÁC LOẠI ITEMS

### 1. Vũ khí (WeaponItem)

```python
from inventory import create_weapon_item

sword = create_weapon_item(
    name="Kiếm sắt",
    weapon_type="Sword",  # Sword, Bow, Staff, Dagger, Axe, etc.
    rarity="Common",      # Common, Uncommon, Rare, Epic, Legendary
    level=1,
    attack=25,
    description="Kiếm thép cơ bản"
)
```

**Hiển thị**: `Kiếm sắt +1 (Common) - ATK: 25`

---

### 2. Core (CoreItem)

```python
from inventory import create_core_item

fire_core = create_core_item(
    name="Hỏa Cốt",
    core_type="Fire",     # Fire, Ice, Lightning, Wind, Earth, etc.
    rarity="Rare",
    level=5,
    bonus_stats={"Strength": 10, "Endurance": 5}
)
```

**Hiển thị**: `Hỏa Cốt +5 (Rare) - Strength+10, Endurance+5`

---

### 3. Runes (RuneItem) - STACKABLE

```python
from inventory import create_rune_item, RuneType

weapon_rune = create_rune_item(
    name="Rune nâng cấp vũ khí",
    rune_type=RuneType.WEAPON_UPGRADE,  # WEAPON_UPGRADE, CORE_UPGRADE, STAT_BOOST
    tier=1,              # 1-5
    quantity=10
)
```

**Hiển thị**: `Rune nâng cấp vũ khí (Tier 1) x10`

**Stacking**: Runes cùng tên và cùng tier sẽ gộp lại

---

### 4. Giáp (ArmorItem)

```python
from inventory import create_armor_item, ArmorType

helmet = create_armor_item(
    name="Mũ sắt",
    armor_type=ArmorType.HELMET,  # HELMET, CHEST, GLOVES, BOOTS
    rarity="Common",
    level=2,
    defense=15
)
```

**Hiển thị**: `Mũ sắt +2 (Common) [Mũ] - DEF: 15`

---

### 5. Nguyên liệu (MaterialItem) - STACKABLE

```python
from inventory import create_material_item, MaterialType

leather = create_material_item(
    name="Da sói",
    material_type=MaterialType.LEATHER,  # LEATHER, CLOTH, MEAT, FISH, HERB
    grade="Fine",        # Normal, Fine, Superior
    source="Monster",    # Monster, Fishing, Exploration, Chest
    quantity=25
)
```

**Hiển thị**: `Da sói (Fine) x25`

**Nguồn nguyên liệu**:
- **Da/Vải**: Từ quái vật
- **Thịt**: Từ quái vật
- **Cá**: Từ câu cá (fishing)
- **Thảo dược**: Thám hiểm hoặc rương kho báu

**Stacking**: Nguyên liệu cùng tên và cùng grade sẽ gộp lại

---

### 6. Quặng (OreItem) - STACKABLE

```python
from inventory import create_ore_item

iron = create_ore_item(
    name="Quặng sắt",
    ore_type="Iron",     # Iron, Copper, Gold, Silver, Mithril, Adamantite, etc.
    grade="Normal",      # Normal, Fine, Superior
    source="Mining",     # Mining, Chest
    quantity=50
)
```

**Hiển thị**: `Quặng sắt (Normal) x50`

**Nguồn**: Đào đá (mining) hoặc rương kho báu

**Stacking**: Quặng cùng tên và cùng grade sẽ gộp lại

---

### 7. Gỗ (WoodItem) - STACKABLE

```python
from inventory import create_wood_item

oak = create_wood_item(
    name="Gỗ sồi",
    wood_type="Oak",     # Oak, Pine, Maple, Birch, Elder, etc.
    grade="Normal",      # Normal, Fine, Superior
    source="Logging",    # Logging, Chest
    quantity=40
)
```

**Hiển thị**: `Gỗ sồi (Normal) x40`

**Nguồn**: Chặt cây (logging) hoặc rương kho báu

**Stacking**: Gỗ cùng tên và cùng grade sẽ gộp lại

---

### 8. Tiền tệ (Currency)

Tiền tệ được quản lý bởi `CurrencyWallet` (không lưu trong inventory)

```python
from currencies import CurrencyWallet

wallet = CurrencyWallet(gold=500, magic_stone=50)
inv.currency_wallet = wallet  # Link wallet vào inventory
```

---

## 💻 API USAGE

### Tạo Inventory

```python
from inventory import Inventory
from currencies import CurrencyWallet

# Tạo inventory
inv = Inventory()

# Link currency wallet
wallet = CurrencyWallet(gold=100, magic_stone=10)
inv.currency_wallet = wallet
```

---

### Thêm Items

```python
from inventory import *

# Thêm vũ khí
sword = create_weapon_item("Kiếm sắt", "Sword", "Common", 1, 25)
result = inv.add_item(sword)

# result = {
#     "success": True,
#     "message": "Đã nhận 1x Kiếm sắt",
#     "item_id": "Kiếm sắt_a1b2c3d4"
# }

# Thêm materials (stackable)
leather1 = create_material_item("Da sói", MaterialType.LEATHER, "Fine", "Monster", 25)
inv.add_item(leather1)  # Đã nhận 25x Da sói

leather2 = create_material_item("Da sói", MaterialType.LEATHER, "Fine", "Monster", 20)
inv.add_item(leather2)  # Đã thêm 20x Da sói (Total: 45)
```

---

### Xóa/Sử dụng Items

```python
# Xóa item
result = inv.remove_item(
    category=ItemCategory.RUNE,
    item_id="Rune nâng cấp vũ khí_tier1",
    quantity=5
)

# result = {
#     "success": True,
#     "message": "Đã dùng 5x Rune nâng cấp vũ khí (Còn: 10)",
#     "removed_item": <RuneItem>
# }
```

---

### Lấy Items

```python
# Lấy 1 item cụ thể
item = inv.get_item(ItemCategory.WEAPON, "Kiếm sắt_a1b2c3d4")

# Lấy tất cả items trong category
weapons = inv.get_category_items(ItemCategory.WEAPON)
materials = inv.get_category_items(ItemCategory.MATERIAL)

# Đếm số items trong category
weapon_count = inv.get_total_count(ItemCategory.WEAPON)  # 2
```

---

### Tìm kiếm Items

```python
# Tìm items theo keyword
results = inv.search_items("sắt")

# results = {
#     ItemCategory.WEAPON: [<WeaponItem: Kiếm sắt>],
#     ItemCategory.ARMOR: [<ArmorItem: Mũ sắt>, <ArmorItem: Ủng sắt>],
#     ItemCategory.ORE: [<OreItem: Quặng sắt>]
# }

for category, items in results.items():
    print(f"{category.value}:")
    for item in items:
        print(f"  • {item}")
```

---

### Hiển thị Inventory

```python
# Hiển thị toàn bộ túi đồ
print(inv.display_inventory())

# Hiển thị chỉ 1 category
print(inv.display_inventory(category=ItemCategory.MATERIAL))

# Tóm tắt túi đồ
print(inv.get_summary())
```

**Output example**:
```
============================================================
📦 TÚI ĐỒ
============================================================

【Vũ khí】
  (2/50)
  • Kiếm sắt +1 (Common) - ATK: 25
  • Cung gỗ +3 (Uncommon) - ATK: 40

【Core】
  (2/50)
  • Hỏa Cốt +5 (Rare) - Strength+10, Endurance+5
  • Băng Cốt +7 (Epic) - Intelligence+15, Agility+8

【Runes】
  • Rune nâng cấp vũ khí (Tier 1) x15
  • Rune nâng cấp Core (Tier 2) x7

【Tiền tệ】
  💰 Gold: 500
  💎 Magic Stone: 50
============================================================
```

---

## 🔄 CƠ CHẾ STACKING

### Items KHÔNG stack (Unique)
- **Vũ khí**: Mỗi vũ khí riêng biệt (có thể +level khác nhau)
- **Core**: Mỗi core riêng biệt
- **Giáp**: Mỗi giáp riêng biệt

### Items TỰ ĐỘNG stack (Stackable)
- **Runes**: Stack theo `name + tier`
- **Nguyên liệu**: Stack theo `name + grade`
- **Quặng**: Stack theo `name + grade`
- **Gỗ**: Stack theo `name + grade`

**Ví dụ stacking**:
```python
# Thêm 25 Da sói (Fine)
leather1 = create_material_item("Da sói", MaterialType.LEATHER, "Fine", "Monster", 25)
inv.add_item(leather1)  # Đã nhận 25x Da sói

# Thêm thêm 20 Da sói (Fine) → STACK
leather2 = create_material_item("Da sói", MaterialType.LEATHER, "Fine", "Monster", 20)
inv.add_item(leather2)  # Đã thêm 20x Da sói (Total: 45)

# Thêm Da sói (Normal) → KHÔNG STACK (khác grade)
leather3 = create_material_item("Da sói", MaterialType.LEATHER, "Normal", "Monster", 10)
inv.add_item(leather3)  # Đã nhận 10x Da sói
```

---

## 🎯 GIỚI HẠN TÚI ĐỒ

```python
# Tùy chỉnh giới hạn
inv = Inventory(
    max_weapons=100,
    max_cores=100,
    max_runes=999,
    max_armors=100,
    max_materials=999,
    max_ores=999,
    max_woods=999
)
```

**Default limits**:
- Vũ khí/Core/Giáp: **50** items
- Runes/Materials/Ores/Woods: **999** items
- Currency: **Không giới hạn**

---

## 🔗 TÍCH HỢP VỚI CÁC HỆ THỐNG KHÁC

### Với Monster Rewards
```python
from currencies import earn_from_monster
import random

# Nhận gold + exp từ quái
reward = earn_from_monster(wallet, "hard", random.Random())

# Thêm nguyên liệu từ quái
meat = create_material_item("Thịt heo rừng", MaterialType.MEAT, "Normal", "Monster", 5)
inv.add_item(meat)

leather = create_material_item("Da quái", MaterialType.LEATHER, "Fine", "Monster", 3)
inv.add_item(leather)
```

### Với Crafting System (future)
```python
# Sử dụng nguyên liệu để craft
inv.remove_item(ItemCategory.MATERIAL, "Da sói_Fine", 10)
inv.remove_item(ItemCategory.ORE, "Quặng sắt_Normal", 5)
inv.remove_item(ItemCategory.WOOD, "Gỗ sồi_Normal", 3)

# Tạo item mới
crafted_armor = create_armor_item("Giáp da sói", ArmorType.CHEST, "Rare", 5, 45)
inv.add_item(crafted_armor)
```

### Với Fishing System (future)
```python
# Câu được cá
fish = create_material_item("Cá hồi", MaterialType.FISH, "Fine", "Fishing", 3)
inv.add_item(fish)
```

### Với Mining/Logging (future)
```python
# Đào được quặng
ore = create_ore_item("Quặng vàng", "Gold", "Fine", "Mining", 5)
inv.add_item(ore)

# Chặt được gỗ
wood = create_wood_item("Gỗ sồi", "Oak", "Normal", "Logging", 10)
inv.add_item(wood)
```

---

## 📝 LƯU Ý

1. **Item IDs**: Tự động generate, không cần manual
   - Equipment: `name_uuid` (unique)
   - Stackable: `name_grade` (shared)

2. **Stacking**: Tự động khi add item có cùng ID

3. **Currency**: Được quản lý riêng bởi `CurrencyWallet`, không qua inventory add/remove

4. **Limits**: Chỉ áp dụng cho equipment (weapons/cores/armors), stackable items không giới hạn (dùng max quantity thay vì max slots)

5. **Source tracking**: Mỗi material/ore/wood có field `source` để biết nguồn gốc

---

## 🧪 TESTING

```bash
python test_inventory.py
```

Test coverage:
- ✅ Thêm tất cả 8 loại items
- ✅ Stacking mechanics (runes, materials, ores, woods)
- ✅ Remove items với quantity
- ✅ Search items
- ✅ Display inventory (full & by category)
- ✅ Inventory limits
- ✅ Currency integration
