"""
HỆ THỐNG PROGRESSION & SCALING - Discord RPG Bot
================================================

📊 LEVEL & STAT ALLOCATION SYSTEM
==================================

Mỗi lần level up, nhân vật nhận +5 điểm phân phối (stat points).

Nhân vật có 8 chỉ số chính:

1. VIGOR (HPPool, Defense)
   +1 Vigor → HP +5 +5%max_HP, DEF +1, RES +1 (tất cả)

2. MIND (ManaPool, Shielding)
   +1 Mind → MP +5 +5%max_MP, TS +1, RES +1 (tất cả)

3. ENDURANCE (Durability, Stamina)
   +1 Endurance → DEF +5, RES +2 (tất cả), Stamina +2

4. LUCKY (Status Effects, Loot)
   +1 Lucky → Status_Damage +5, Drop_Rate +0.5%, RES +5 (tất cả)

5-8. STRENGTH, DEXTERITY, INTELLIGENCE, FAITH
   → Ảnh hưởng đến tính toán sát thương vũ khí (weapon scaling)


⚔️ WEAPON SCALING SYSTEM
========================

Vũ khí có scaling grades cho 4 chỉ số (STR/DEX/INT/FAI):
- E: 0-25% (midpoint: 12.5%)
- D: 26-40% (midpoint: 33%)
- C: 41-55% (midpoint: 48%)
- B: 56-70% (midpoint: 63%)
- A: 71-85% (midpoint: 78%)
- S: 86-100% (midpoint: 93%)

Công thức tính Attack:
  1. Base Attack: Damage base của vũ khí
  2. Scaling Bonus: Σ(char_stat * grade_pct) cho từng stat có scaling
  3. Final Attack = Base + Scaling
  4. Damage Distribution: Chia proportionally theo base damage split

Ví dụ:
  - Vũ khí: Base 100 (80 slash, 10 impact, 10 pierce)
  - Scaling: STR C (45%), DEX C (50%)
  - Character: STR 100, DEX 50
  
  → STR bonus = 100 * 0.45 = 45
  → DEX bonus = 50 * 0.50 = 25
  → Total scaling = 70
  → Final Attack = 100 + 70 = 170
  
  Distribution (proportional):
    - slash: 80 + 70*0.80 = 136
    - impact: 10 + 70*0.10 = 17
    - pierce: 10 + 70*0.10 = 17


🔧 RUNIC ENHANCEMENT (Weapon Augmentation)
===========================================

Runes thêm damage vào vũ khí theo 2 kiểu:
1. Flat bonus: +X damage (ví dụ: +90 Slash)
2. Percentage bonus: +X% final_attack (ví dụ: +90% Fire)

Ví dụ 2 (kèm Runes):
  - Base vũ khí + scaling = 170 (136 slash, 17 impact, 17 pierce)
  - Rune 1: +90 Slash
    → Slash = 136 + 90 = 226
  - Rune 2: +90% Fire (của final 170)
    → Fire = 170 * 0.90 = 153
  - Rune 3: +50 Impact
    → Impact = 17 + 50 = 67
  
  Total = 226 + 67 + 17 + 153 = 463


📋 IMPLEMENTATION USAGE
=======================

from character_progression import (
    CharacterProgression,
    ScalingGrade,
    WeaponScalingStats,
    calculate_weapon_attack_with_scaling
)

# Tạo character progression
prog = CharacterProgression(level=1)

# Level up
prog.level_up()  # Level 2, +5 points

# Allocate points
prog.allocate_stat("strength", 20)
prog.allocate_stat("dexterity", 15)

# Áp dụng vào character stats
from stats import CharacterStats
char = CharacterStats()
report = prog.apply_to_character_stats(char)

# Tính weapon attack với scaling
scaling_info = WeaponScalingStats(
    strength_grade=ScalingGrade.C,
    dexterity_grade=ScalingGrade.B
)

base_attack = {"slash": 80, "fire": 20}
result = calculate_weapon_attack_with_scaling(base_attack, scaling_info, prog)

# Result contains:
# {
#   'base_total': 100,
#   'scaling_bonuses': {'strength': 48.0, 'dexterity': 58.5},
#   'scaling_total': 106.5,
#   'final_total': 206.5,
#   'damage_split': {'slash': 165.2, 'fire': 41.3},
#   'base_split': {'slash': 80, 'fire': 20}
# }


🧪 TESTING
===========

python test_progression.py
  - Level up mechanics
  - Stat allocation
  - Apply to character
  - Weapon scaling calculations
  - Rune bonuses simulation
"""

# Quick reference

STAT_BENEFITS = {
    "vigor": {
        "description": "Tăng HP, DEF, tất cả RES",
        "hp_flat": "+5 per point",
        "hp_percent": "+5% max HP per point",
        "def": "+1 per point",
        "res": "+1 per point"
    },
    "mind": {
        "description": "Tăng MP, TS, tất cả RES",
        "mp_flat": "+5 per point",
        "mp_percent": "+5% max MP per point",
        "ts": "+1 per point",
        "res": "+1 per point"
    },
    "endurance": {
        "description": "Tăng DEF, RES, Stamina",
        "def": "+5 per point",
        "res": "+2 per point",
        "stamina": "+2 per point"
    },
    "lucky": {
        "description": "Tăng Status Damage, Drop Rate, RES",
        "status_damage": "+5 per point",
        "drop_rate": "+0.5% per point",
        "res": "+5 per point"
    },
    "strength": {
        "description": "Scaling chỉ số cho vũ khí",
        "weapon_scaling": "Áp dụng cùng grade scaling"
    },
    "dexterity": {
        "description": "Scaling chỉ số cho vũ khí",
        "weapon_scaling": "Áp dụng cùng grade scaling"
    },
    "intelligence": {
        "description": "Scaling chỉ số cho vũ khí",
        "weapon_scaling": "Áp dụng cùng grade scaling"
    },
    "faith": {
        "description": "Scaling chỉ số cho vũ khí",
        "weapon_scaling": "Áp dụng cùng grade scaling"
    }
}

SCALING_GRADES = {
    "E": "0-25%",
    "D": "26-40%",
    "C": "41-55%",
    "B": "56-70%",
    "A": "71-85%",
    "S": "86-100%"
}
