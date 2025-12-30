# Rune Expansion System

## Overview
Two new consumable items that permanently double the rune capacity of Cores or Weapons.

## Items

### Core Expansion Rune
- **Effect**: Doubles the current rune capacity of a Core
- **Type**: Consumable (instant, permanent)
- **Price**: 
  - Buy: 5,000 Magic Stones
  - Sell: 2,500 Magic Stones
- **Usage**: `apply_consumable("core_expansion_rune", character, core=core_instance)`

### Weapon Expansion Rune
- **Effect**: Doubles the current rune capacity of a Weapon
- **Type**: Consumable (instant, permanent)
- **Price**: 
  - Buy: 5,000 Magic Stones
  - Sell: 2,500 Magic Stones
- **Usage**: `apply_consumable("weapon_expansion_rune", character, weapon=weapon_instance)`

## Mechanics

### Capacity Calculation
- **Base capacity**: Equal to item level (e.g., level 10 core = 10 capacity)
- **After expansion**: Doubles the current total capacity
- **Stacking**: Can be used multiple times for exponential growth

### Examples

#### Core Expansion
```
Level 10 Core:
- Initial: 10 capacity
- After 1st expansion: 20 capacity
- After 2nd expansion: 40 capacity
- After 3rd expansion: 80 capacity
```

#### Weapon Expansion
```
Level 15 Weapon:
- Initial: 15 capacity
- After 1st expansion: 30 capacity
- After 2nd expansion: 60 capacity
```

## Implementation Details

### Files Modified
1. **consumables.py**
   - Added `CORE_EXPANSION` and `WEAPON_EXPANSION` to `BuffType` enum
   - Added `RUNE_EXPANSION_EFFECTS` dictionary
   - Updated `apply_consumable()` to handle expansion effects
   - Updated `get_consumable_effects()` to check expansion items

2. **item_catalog.py**
   - Added prices for `core_expansion_rune` and `weapon_expansion_rune`
   - Priced at 5,000 Magic Stones (buy) / 2,500 Magic Stones (sell)

3. **test_expansion_runes.py**
   - Comprehensive test suite demonstrating:
     - Core expansion with rune attachments
     - Weapon expansion with rune attachments
     - Multiple expansions stacking
     - Price display

### Integration with Existing Systems

#### ItemRunes.expand_capacity()
Uses the existing `expand_capacity(amount)` method in `runes.py`:
```python
def expand_capacity(self, amount: int = 1) -> int:
    """Increase capacity via expansion runes/items."""
    self.extra_capacity += max(0, int(amount))
    return self.capacity_limit()
```

#### Doubling Logic
The expansion doubles the **current total capacity** (base + extra):
```python
current_capacity = core.runes.capacity_limit()
double_amount = current_capacity
new_capacity = core.runes.expand_capacity(double_amount)
```

## Usage Examples

### Basic Usage
```python
from consumables import apply_consumable
from cores import create_core
from weapons import create_weapon
from stats import CharacterStats

character = CharacterStats()
core = create_core("martial_core", level=10)
weapon = create_weapon("longsword", level=15)

# Expand core capacity
result = apply_consumable("core_expansion_rune", character, core=core)
# Result: "Core capacity tăng gấp đôi: 10 → 20"

# Expand weapon capacity
result = apply_consumable("weapon_expansion_rune", character, weapon=weapon)
# Result: "Weapon capacity tăng gấp đôi: 15 → 30"
```

### Error Handling
```python
# Without providing core/weapon
result = apply_consumable("core_expansion_rune", character)
# Result: {"success": False, "message": "Cần có Core để sử dụng Core Expansion Rune"}

result = apply_consumable("weapon_expansion_rune", character)
# Result: {"success": False, "message": "Cần có Weapon để sử dụng Weapon Expansion Rune"}
```

## Strategic Value

### High-End Builds
- Allows players to equip more high-level runes
- Essential for min-maxing character builds
- Expensive but powerful late-game item

### Capacity Progression
- Level 10 item: 10 → 20 → 40 → 80
- Level 20 item: 20 → 40 → 80 → 160
- Level 30 item: 30 → 60 → 120 → 240

### Cost-Benefit Analysis
- 1 expansion = 5,000 Magic Stones
- Level 10 rune upgrade (9→10) = 5,120 Magic Stones
- Expansion provides space for multiple high-level runes
- More valuable than single rune upgrades for diverse builds
