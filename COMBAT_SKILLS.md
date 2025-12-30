# HỆ THỐNG COMBAT & SKILL TREE

## 📋 TỔNG QUAN

### Combat System
- **5 slots** cho player party và enemy party
- **Random 1-5 enemies** mỗi battle
- **4 actions**: Fight, Skill, Item, Escape
- **Turn-based combat** với target selection
- **Taunt mechanics** để control enemy aggro

### Skill Tree System
- Skills **không học qua level up**
- Phải đến **trung tâm chuyển nghề** để học
- Cần **gold + magic stone** để unlock
- Unlock **vĩnh viễn** sau khi học
- Khi đổi nghề: giữ **jobless skills + skills từ nghề đã học**
- Có thể **equip/unequip** skills để giảm lựa chọn

---

## ⚔️ COMBAT MECHANICS

### Battle Structure
```
[Player Slot 1] [Player Slot 2] [Player Slot 3] [Player Slot 4] [Player Slot 5]
                              VS
[Enemy Slot 1]  [Enemy Slot 2]  [Enemy Slot 3]  [Enemy Slot 4]  [Enemy Slot 5]
```

### Combat Actions

#### 1. Fight (Đánh thường)
- Sát thương: **50%** weapon damage
- Không tốn mana
- Luôn available

#### 2. Skill (Kỹ năng)
- Sát thương phụ thuộc vào skill
- Tốn mana
- Cần đã unlock và equipped

#### 3. Item (Dùng đồ)
- Sử dụng potion/food từ inventory
- Hồi máu, hồi mana, buff

#### 4. Escape (Rút lui)
- Thoát khỏi combat (có % thành công)

### Target Selection
- **1 enemy**: Tấn công thẳng, không cần chọn
- **2+ enemies**: Hiển thị menu chọn target

### Enemy Targeting
- Random target trong party
- Mỗi player có **equal chance** bị nhắm (5 người = 20% mỗi người)
- **Taunt effect**: Enemy ưu tiên tấn công người taunt (3 turns)

---

## 🎯 SKILL TREE

### Jobless Skills (Free - 0 gold)
| Skill | Mana | Effect |
|-------|------|--------|
| **Stance: Attack** | 50 | Tăng 50% physical attack, max 6 stacks |
| **Stance: Defend** | 50 | Tăng 50% defense, max 6 stacks |
| **Stance: Parry** | 70 | Giảm 50% damage nhận, phản 40% damage (1 turn) |

### Trainee Warrior
| Skill | Mana | Cost | Effect |
|-------|------|------|--------|
| **Strikes** | 10 | 200g/20ms | 70% damage |
| **Double Strikes** | 20 | 300g/30ms | 2 đòn 45% damage |
| **Focus** | 30 | 400g/40ms | Next hit x2 damage (max stack: 1) |
| **Taunt** | 30 | 500g/50ms | All enemies -20% attack, taunt 3 turns |

### Trainee Thief
| Skill | Mana | Cost | Effect |
|-------|------|------|--------|
| **Shiv** | 10 | 200g/20ms | 70% damage |
| **Critical Strikes** | 20 | 300g/30ms | 70% damage, guaranteed crit |
| **Evasion** | 30 | 400g/40ms | 40% dodge chance, 3 turns |
| **Poisoned Shiv** | 10 | 500g/50ms | 60% damage, 100% poison |

### Trainee Mage
| Skill | Mana | Cost | Effect |
|-------|------|------|--------|
| **Energy Ball** | 10 | 200g/20ms | 70% damage |
| **Fire Ball** | 25 | 300g/30ms | 100% damage, 100% fire |
| **Meditation** | 0 | 400g/40ms | Hồi 40% max mana |
| **Magic Shield** | 25% | 500g/50ms | Tạo khiên = 25% max mana |

### Trainee Cleric
| Skill | Mana | Cost | Effect |
|-------|------|------|--------|
| **Holy Shock** | 15 | 200g/20ms | AOE all enemies 45% damage |
| **Holy Fist** | 25 | 300g/30ms | 100% damage |
| **Healing** | 30 | 400g/40ms | Hồi 30% max HP (single ally) |
| **Pray** | 0 | 500g/50ms | Hồi 10% HP + 15% MP (self) |

### Novice Warrior
| Skill | Mana | Cost | Effect |
|-------|------|------|--------|
| **Sweep Kick** | 50 | 1000g/100ms | Main 100%, sides 60% damage |
| **Bashing Strikes** | 35 | 1200g/120ms | 90% damage, 50% stun |
| **Fury Roar** | 50 | 1500g/150ms | All enemies -30% attack (max 6 stacks) |
| **Pain and Gain** | 45 | 1800g/180ms | Khi bị đánh hồi 4% max HP, 5 turns |

### Novice Thief
| Skill | Mana | Cost | Effect |
|-------|------|------|--------|
| **Improved Shiv** | 30 | 1000g/100ms | 110% damage |
| **Rapid Thrust** | 45 | 1200g/120ms | 3 đòn 60% damage |
| **Instinct** | 50 | 1500g/150ms | Chắc chắn né 2 đòn |
| **Cheat Death** (P) | - | 2000g/200ms | Khi HP=0, hồi 8% HP (1 lần) |

### Novice Mage
| Skill | Mana | Cost | Effect |
|-------|------|------|--------|
| **Fire Arrows** | 75 | 1000g/100ms | 3 đòn 90%, 75% fire mỗi đòn |
| **Ice Shattering** | 75 | 1200g/120ms | AOE 60% damage, 50% frost |
| **Spiked Wall** | 60 | 1500g/150ms | Miễn nhiễm 2 turns |
| **Innate Magic** (P) | - | 1800g/180ms | Mỗi turn hồi 5% mana |

### Novice Cleric
| Skill | Mana | Cost | Effect |
|-------|------|------|--------|
| **Aura** | 10% | 1000g/100ms | +10% mana cost as damage |
| **Divine Sword** | 75 | 1200g/120ms | 150% damage |
| **Healing Light** | 100 | 1500g/150ms | AOE hồi 30% HP toàn đội |
| **Purification** | 60 | 1800g/180ms | Thanh tẩy debuffs + status effects |

---

## 💻 API USAGE

### Skill Learning

```python
from skills import SkillManager, ALL_SKILLS
from currencies import CurrencyWallet

# Tạo wallet và skill manager
wallet = CurrencyWallet(gold=5000, magic_stone=500)
skill_mgr = SkillManager()

# Unlock skill
result = skill_mgr.unlock_skill("stance_attack", wallet)
print(result['message'])  # ✨ Đã unlock Stance: Attack!

# Check available skills
available = skill_mgr.get_available_skills(CharacterClass.TRAINEE_WARRIOR)
print(f"Available: {len(available)} skills")

# Unequip skill để giảm lựa chọn
result = skill_mgr.unequip_skill("focus")
print(result['message'])  # ❌ Đã gỡ Focus

# Equip lại
result = skill_mgr.equip_skill("focus")
print(result['message'])  # ✅ Đã trang bị Focus
```

### Combat System

```python
from combat import CombatState, Combatant, CombatStats, create_simple_enemy

# Tạo player
player_stats = CombatStats(
    max_hp=500, current_hp=500,
    max_mana=200, current_mana=200,
    physical_attack=80, magic_attack=50, defense=30
)

player = Combatant(
    combatant_id="player_1",
    name="Warrior",
    is_player=True,
    stats=player_stats,
    skills=skill_mgr,
    position=0
)

# Tạo enemies
enemy1 = create_simple_enemy("Goblin", level=3, position=0)
enemy2 = create_simple_enemy("Orc", level=4, position=1)

# Start combat
combat = CombatState(
    player_party=[player],
    enemy_party=[enemy1, enemy2]
)

# Display status
combat.display_combat_status()

# Execute basic attack
messages = combat.execute_basic_attack(player, enemy1)
for msg in messages:
    combat.log(msg)

# Execute skill
skill = ALL_SKILLS["double_strikes"]
messages = combat.execute_skill(player, skill, [enemy1])
for msg in messages:
    combat.log(msg)

# Check combat end
result = combat.check_combat_end()
if result == "victory":
    print("🎉 Victory!")
elif result == "defeat":
    print("💀 Defeat!")
```

---

## 🎮 COMBAT FLOW

### Player Turn
1. Display combat status (HP, MP, status effects)
2. Choose action: Fight / Skill / Item / Escape
3. If Skill: Choose skill from equipped skills
4. If multiple enemies: Choose target
5. Execute action
6. Check combat end

### Enemy Turn
1. Each alive enemy takes action
2. Select random target (or taunt target)
3. Execute attack/skill
4. Apply damage/effects
5. Check combat end

### Turn End
1. Process status effects (fire, poison DoT)
2. Decrease buff/debuff durations
3. Trigger passives (Innate Magic: +5% mana)
4. Remove expired effects
5. Increment turn counter

---

## 🔧 SKILL MECHANICS

### Stance System
- **Stack up to 6 times**
- Each stack: +50% attack/defense
- Permanent until combat ends

Example:
```
Turn 1: Stance Attack → 1.5x attack
Turn 2: Stance Attack → 2.0x attack
Turn 3: Stance Attack → 2.5x attack
...
Turn 6: Stance Attack → 4.0x attack (max)
```

### Focus Mechanic
- Use Focus → next damage skill **x2**
- Only applies to **first hit** if multi-hit
- Max stack: 1

Example:
```
Turn 1: Focus
Turn 2: Double Strikes
  - Hit 1: 45% → 90% (Focus applied)
  - Hit 2: 45% (normal)
```

### Parry System
- Active **1 turn only**
- Reduce incoming damage **50%**
- Counter **40%** weapon damage to attacker

### Pain and Gain
- When hit → heal **4% max HP**
- Triggers **every hit**
- Lasts **5 turns**

Example (Max HP = 100):
```
HP = 100
Take 10 damage → HP = 90
Pain and Gain → HP = 94 (+4)

Take 10 damage again → HP = 84
Pain and Gain → HP = 88 (+4)
```

### Magic Shield
- Cost: **25% max mana**
- Creates temporary shield
- Shield = mana spent
- Stacks with existing shield

### Cheat Death (Passive)
- When HP reaches 0 → revive with **8% max HP**
- **One-time use** per safe zone visit
- Auto-triggers (no action needed)

---

## 🌟 STATUS EFFECTS

| Effect | Duration | Damage |
|--------|----------|--------|
| **Fire** | 3 turns | 20% weapon damage per turn |
| **Poison** | 3 turns | 20% weapon damage per turn |
| **Frost** | 3 turns | Slow (future) |
| **Stun** | 1 turn | Cannot act |
| **Taunt** | 3 turns | Force target attacker |

---

## 📊 CLASS SKILL RETENTION

### Rule
**Giữ skills từ jobless + các nghề đã học**

### Example 1: Warrior → Mage
```
Unlocked:
- Jobless: Stance Attack, Stance Defend, Stance Parry
- Trainee Warrior: Strikes, Double Strikes, Focus

Change to Trainee Mage:
Available: Stance Attack, Stance Defend, Stance Parry ✓
Lost: Strikes, Double Strikes, Focus ✗
```

### Example 2: Warrior → Mage → Warrior
```
Unlocked:
- Jobless: All
- Trainee Warrior: All
- Trainee Mage: Energy Ball, Fire Ball, Meditation

Change to Trainee Warrior:
Available: Jobless + Trainee Warrior skills ✓
Lost: Trainee Mage skills ✗

Change to Trainee Mage:
Available: Jobless + Trainee Mage skills ✓
```

---

## 🧪 TESTING

```bash
python test_combat.py
```

Test coverage:
- ✅ Skill learning với gold/magic stone
- ✅ Basic combat (Fight action)
- ✅ Skill combat (Stance, Focus, Double Strikes)
- ✅ Mage skills (Shield, Fire Ball, Meditation)
- ✅ Class change skill retention
- ✅ Equip/unequip skills

---

## 📝 FILES

- **skills.py**: Skill definitions, Skill tree, SkillManager
- **combat.py**: Combat system, turn-based mechanics, damage calculation
- **test_combat.py**: Comprehensive tests
- **COMBAT_SKILLS.md**: This documentation
