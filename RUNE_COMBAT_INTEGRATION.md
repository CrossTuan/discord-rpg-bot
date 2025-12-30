# Rune System Integration with Combat

## Successfully Integrated Features

### 1. Per-Turn HP Regeneration (Restoration Rune)
- **Location**: `combat.py` → `Combatant.process_turn_end()`
- **Effect**: Restores HP each turn based on `character_stats.rune_hp_restore_percent`
- **Formula**: `hp_restore = max_hp × rune_percent`
- **Test Result**: ✅ 3% HP/turn = 3 HP restored (70→73 HP)

### 2. Per-Turn MP Regeneration (Absorb Mana Rune)
- **Location**: `combat.py` → `Combatant.process_turn_end()`
- **Effect**: Restores MP each turn based on `character_stats.rune_mana_restore_percent`
- **Formula**: `mp_restore = max_mana × rune_percent`
- **Note**: Small percentages may round to 0 (e.g., 30 MP × 2% = 0.6 → 0)

### 3. Blood Shield Generation (Blood Shield Rune)
- **Location**: `combat.py` → `Combatant.process_turn_end()`
- **Effect**: Generates TS each turn based on max HP
- **Formula**: `ts_gain = max_hp × rune_percent`
- **Cap**: Maximum TS from blood shield = 100% of max HP
- **Test Result**: ✅ 6% HP/turn = 12 TS per turn (0→12→24 TS)

### 4. Arcane Shield Generation (Arcane Shield Rune)
- **Location**: `combat.py` → `Combatant.process_turn_end()`
- **Effect**: Generates TS each turn based on max MP
- **Formula**: `ts_gain = max_mana × rune_percent`
- **Cap**: Maximum TS from arcane shield = 100% of max MP
- **Note**: Processes before base shield regen

### 5. Mana Cost Reduction (Efficiency Rune)
- **Location**: `combat.py` → `CombatState.execute_skill()`
- **Effect**: Reduces mana cost of skills
- **Formula**: `final_cost = base_cost × (1 - reduction_percent)`
- **Test Result**: ✅ 16% reduction on 25 mana = 21 mana cost (100→79 MP)

### 6. Skill Damage Bonus (Strength Rune)
- **Location**: `combat.py` → `CombatState.execute_skill()` (damage calculation)
- **Effect**: Increases damage dealt by skills
- **Formula**: `final_damage = skill_damage × (1 + bonus_percent)`
- **Test Result**: ✅ 20% bonus on 70 damage = 84 damage (shield absorbed)

## Integration Details

### Character Stats Link
- Added `character_stats: Optional[object]` field to `Combatant` class
- Links to the full `CharacterStats` object which holds rune-applied bonuses
- Allows access to rune effect fields like:
  - `rune_hp_restore_percent`
  - `rune_mana_restore_percent`
  - `blood_shield_percent`
  - `arcane_shield_percent`
  - `mana_cost_reduction_percent`
  - `skill_damage_bonus_percent`

### Processing Order in `process_turn_end()`
1. HP Restoration (from Restoration rune)
2. MP Restoration (from Absorb Mana rune)
3. Blood Shield generation (TS from HP)
4. Arcane Shield generation (TS from MP)
5. Base shield regen (3% max_shield)
6. Buff/debuff duration decrease
7. Status effect DoT and expiration

### Skill Execution with Runes
1. Calculate base mana cost from skill
2. **Apply Efficiency reduction** → final mana cost
3. Check if player can afford
4. Deduct mana
5. Calculate skill damage
6. **Apply Strength bonus** → final damage
7. Apply other modifiers (focus, crit, etc.)
8. Deal damage

## Usage Example

```python
from combat import Combatant, CombatStats
from stats import CharacterStats
from runes import RuneSystem, ItemRunes, build_core_rune, RuneType, apply_core_runes_to_character, EquipmentType

# Create character
character = CharacterStats(hp=200, max_hp=200, mp=50, max_mp=50)

# Setup rune system
system = RuneSystem()
core_runes = ItemRunes(item_type=EquipmentType.CORE, item_level=10, system=system)

# Attach runes
core_runes.attach(build_core_rune(RuneType.RESTORATION, level=2))  # 3% HP/turn
core_runes.attach(build_core_rune(RuneType.EFFICIENCY, level=3))   # 16% mana reduction
core_runes.attach(build_core_rune(RuneType.STRENGTH, level=4))     # 20% skill damage

# Apply runes to character
apply_core_runes_to_character(character, core_runes)

# Create combatant with character stats linked
stats = CombatStats(max_hp=200, current_hp=150, max_mana=50, current_mana=50, ...)
combatant = Combatant(
    combatant_id="player1",
    name="Hero",
    is_player=True,
    stats=stats,
    character_stats=character  # LINK HERE
)

# Runes will now automatically apply during:
# - combatant.process_turn_end() → HP/MP regen, shield generation
# - combat.execute_skill() → mana cost reduction, damage bonus
```

## Test Coverage

All rune effects tested in `test_rune_combat.py`:
- ✅ HP restoration per turn
- ✅ MP restoration per turn (note: small values may round to 0)
- ✅ Blood Shield generation
- ✅ Arcane Shield generation (stacks with Blood Shield)
- ✅ Mana cost reduction on skills
- ✅ Skill damage bonus

## Notes

1. **Small Percentages**: Very small regen percentages (e.g., 2% of 30 MP = 0.6) round down to 0. Consider showing fractional values or using higher level runes.

2. **Shield Stacking**: Blood Shield and Arcane Shield stack together but have separate caps:
   - Blood Shield cap = 100% max HP
   - Arcane Shield cap = 100% max MP
   - Combined they can exceed base max_shield if sum is higher

3. **Damage Application**: Strength rune bonus applies AFTER skill multiplier but BEFORE focus/crit multipliers.

4. **Character Stats Required**: For rune effects to work in combat, you MUST pass `character_stats` parameter when creating `Combatant`.

## Future Enhancements

Consider adding:
- Visual indicators for active rune effects
- Rune effect tooltips in combat log
- Summary of rune bonuses at combat start
- Weapon rune integration (Power Overload, Arcane Leech need damage calculation hooks)
