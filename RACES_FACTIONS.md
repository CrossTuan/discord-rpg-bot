# HỆ THỐNG RACES & FACTIONS - Discord RPG Bot

## 📋 TỔNG QUAN

Hệ thống bao gồm **4 Factions** với **12 Races**, mỗi race có passive ability riêng biệt.

---

## ⚔️ FACTIONS & RELATIONSHIPS

### 1. **The Alliance** 🛡️
*"Họ yêu hòa bình nhưng sẽ không khoan nhượng cho những kẻ phá hoại hòa bình của họ."*

**Enemy:** The Bloodbound

**Races:**
- **Human** - Fortune's Favor: +30% drop rate
- **Elf** - Mana Shield: TS = max MP mỗi turn
- **Dwarf** - Ironclad Endurance: +100% stamina

---

### 2. **The Bloodbound** 🩸
*"Họ tôn thờ chiến tranh, họ coi các vết sẹo là huân chương, máu đổ xuống từ chiến tranh là vinh quang. Họ luôn mong muốn cái chết của mình trên chiến trận."*

**Enemy:** The Alliance

**Races:**
- **Orc** - Bloodrage: Máu càng ít ATK càng cao (max +50% ATK tại 25% HP)
  - Formula: `ATK_bonus = min(50%, (100 - hp_percent) / 1.5)`
- **Blood Elf** - Blood Magic: Chuyển toàn bộ MP thành HP, dùng HP để cast skill
- **Troll** - Regeneration: Hồi 8% max HP mỗi turn

---

### 3. **Fang and Claw** 🐾
*"Họ tôn thờ sự sống, họ trân trọng những sinh mạng và cách chúng được sinh ra và chết đi một cách tự nhiên, nếu có thế lực đe dọa đến dòng chảy sự sống họ sẽ đến và ngăn chặn nó."*

**Enemy:** The Underworld

**Races:**
- **Beastman** - Primal Fury: +10% ATK mỗi turn (max +50%)
- **Lizardman** - Scaled Armor: HP càng cao DEF càng cao (max +50% DEF tại >26% HP, <25% HP = 0%)
  - Formula: 
    - `if hp_percent <= 25%: def_bonus = 0`
    - `elif hp_percent >= 100%: def_bonus = 50%`
    - `else: def_bonus = ((hp_percent - 26) / 74) * 49 + 1`
- **Fishman** - Tidal Force: +10% stun chance

---

### 4. **The Underworld** 💀
*"Họ là những đã chết nhưng mang một niềm oán hận, căm thù ngút trời khiến họ đồi mồ sống dậy, giờ đây liệu họ sẽ nắm lấy cơ hội này để sống một cuộc đời thứ hai thật ý nghĩa hay mang nỗi căm hờn, oán giận ấy lan tỏa và phá hủy tất cả những gì cản đường họ trả thù?"*

**Enemy:** Fang and Claw

**Races:**
- **Skeleton** - Boneshield: 
  - Miễn nhiễm slash DoT (direct slash damage vẫn nhận bình thường)
  - -25% tất cả sát thương nhận vào
- **Undead** - Death's Blessing: +100 tất cả resistance
- **Ghoul** - Toxic Bite: 
  - 50% base chance apply toxic (bypass resistance)
  - Nếu vũ khí có toxic: `total = weapon_toxic_chance + 50%`

---

## 🎯 PASSIVE MECHANICS CHI TIẾT

### Static Bonuses (Áp dụng 1 lần khi tạo character)
- **Human**: +30% drop rate
- **Dwarf**: x2 stamina
- **Blood Elf**: HP += MP, MP = 0
- **Undead**: +100 all resistance

### Turn-Based Effects (Áp dụng mỗi turn)
- **Elf**: TS = max_mp
- **Troll**: HP += 8% max_hp
- **Beastman**: ATK bonus tăng +10% (cap 50%)

### Combat Modifiers (Áp dụng khi tính toán damage)
- **Orc**: ATK multiplier dựa trên % HP còn lại
- **Lizardman**: DEF multiplier dựa trên % HP còn lại
- **Skeleton**: 
  - All incoming damage x0.75
  - Slash DoT = 0
- **Fishman**: Stun chance +10%
- **Ghoul**: Toxic application special logic

---

## 💻 USAGE EXAMPLES

### 1. Tạo Character với Race

```python
from stats import CharacterStats
from character_progression import CharacterProgression
from races_factions import CharacterRace, RaceType

# Tạo character
char = CharacterStats()
char.progression = CharacterProgression(level=1)
char.race = CharacterRace(RaceType.HUMAN)

# Áp dụng racial bonuses
char.race.apply_static_bonuses(char)
```

### 2. Combat - Áp dụng Racial Passives

```python
# Mỗi turn bắt đầu
report = char.race.process_turn_start(char)
# → Troll hồi máu, Beastman tăng fury, Elf cập nhật shield

# Tính damage multiplier
damage_mult = char.race.get_damage_multiplier(char)
final_damage = base_damage * damage_mult
# → Orc/Beastman tăng damage

# Tính defense multiplier
def_mult = char.race.get_defense_multiplier(char)
effective_def = base_def * def_mult
# → Lizardman tăng defense

# Tính incoming damage
incoming_mult = char.race.get_incoming_damage_multiplier(char)
final_incoming = damage * incoming_mult
# → Skeleton giảm damage nhận vào

# Modify DoT
slash_dot = char.race.modify_slash_dot(slash_dot_damage)
# → Skeleton miễn nhiễm slash DoT

# Stun bonus
stun_chance = base_stun + char.race.get_stun_bonus()
# → Fishman tăng stun

# Ghoul toxic
chance, bypass = char.race.calculate_ghoul_toxic_chance(weapon_toxic, has_toxic)
# → Ghoul special toxic logic
```

### 3. Kiểm tra Faction Relations

```python
human = CharacterRace(RaceType.HUMAN)
orc = CharacterRace(RaceType.ORC)

# Kiểm tra thù địch
is_enemy = human.is_enemy_with(orc)  # True (Alliance vs Bloodbound)
```

---

## 🧪 TESTING

```bash
# Test hệ thống races & factions
python races_factions.py

# Test tích hợp đầy đủ
python test_race_integration.py
```

---

## 📊 FACTION RELATIONSHIP MATRIX

| Faction         | Enemy          | Neutral                    |
|-----------------|----------------|----------------------------|
| The Alliance    | Bloodbound     | Fang/Claw, Underworld     |
| The Bloodbound  | Alliance       | Fang/Claw, Underworld     |
| Fang and Claw   | Underworld     | Alliance, Bloodbound       |
| The Underworld  | Fang/Claw      | Alliance, Bloodbound       |

---

## 🎮 BALANCE NOTES

### Offensive Races (High Damage)
- **Orc**: Riskier gameplay (low HP = high damage)
- **Beastman**: Ramp-up damage (stronger in long fights)
- **Ghoul**: High toxic application

### Defensive Races (High Survivability)
- **Skeleton**: Overall damage reduction + DoT immunity
- **Undead**: High resistance to all damage types
- **Lizardman**: Tanky when high HP
- **Troll**: Consistent regeneration

### Utility Races
- **Human**: Farming/loot focus
- **Elf**: MP-based shield synergy
- **Dwarf**: Stamina for activities
- **Fishman**: Crowd control (stun)
- **Blood Elf**: High HP pool, no mana

---

## 🔄 INTEGRATION CHECKLIST

- [x] Race enum & faction mapping
- [x] Racial passive definitions
- [x] Static bonuses (apply once)
- [x] Turn-based effects
- [x] Combat modifiers
- [x] Faction relationship checks
- [x] CharacterStats integration
- [x] Full integration testing
- [ ] Combat flow integration (apply damage/defense modifiers)
- [ ] Effect system integration (Ghoul toxic, Skeleton slash immunity)
- [ ] Discord command interface
