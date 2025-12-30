# HỆ THỐNG KINH NGHIỆM (EXPERIENCE SYSTEM)

## 📊 CÔNG THỨC & CƠ CHẾ

### Exp cần để lên level
- **Lv1 → Lv2**: 100 exp (cố định)
- **Công thức từ Lv2 trở đi**:
  ```
  exp_needed = exp_trước_đó + 10 + (exp_trước_đó × 15%)
  ```

### Ví dụ tính toán
```
Lv1 → Lv2: 100 exp
Lv2 → Lv3: 100 + 10 + (100 × 0.15) = 125 exp
Lv3 → Lv4: 125 + 10 + (125 × 0.15) = 153 exp
Lv4 → Lv5: 153 + 10 + (153 × 0.15) = 185 exp
Lv5 → Lv6: 185 + 10 + (185 × 0.15) = 222 exp
```

### Bảng exp requirement (Lv1-10)
| Level | Exp Needed |
|-------|------------|
| Lv 2  | 100        |
| Lv 3  | 125        |
| Lv 4  | 153        |
| Lv 5  | 185        |
| Lv 6  | 222        |
| Lv 7  | 265        |
| Lv 8  | 314        |
| Lv 9  | 371        |
| Lv 10 | 436        |

---

## 🎮 CƠ CHẾ LEVEL UP

### Khi đủ exp
1. Nhân vật level up
2. Exp hiện tại reset về 0
3. Nếu có exp dư (overflow):
   - Tính: `overflow = current_exp - exp_needed`
   - Reset về 0
   - Cộng overflow vào exp mới

### Ví dụ overflow
**Trường hợp 1**: Đúng 100 exp
```
Lv1 (0/100) + 100 exp → Lv2 (0/125)
```

**Trường hợp 2**: 150 exp (overflow 50)
```
Lv1 (0/100) + 150 exp
→ current = 150
→ overflow = 150 - 100 = 50
→ Reset về 0
→ Lv2 (50/125)
```

**Trường hợp 3**: Multiple level ups
```
Lv1 (0/100) + 500 exp
→ Lv2 (overflow = 500-100 = 400)
→ Lv3 (overflow = 400-125 = 275)
→ Lv4 (overflow = 275-153 = 122)
→ Lv4 (122/185)
```

---

## 💰 NGUỒN EXP

### Từ quái vật (Monster rewards)
| Difficulty | Exp Range  | Gold Range |
|------------|------------|------------|
| Easy       | 10-25      | 5-15       |
| Normal     | 25-60      | 15-40      |
| Hard       | 60-150     | 40-100     |
| Boss       | 300-600    | 200-400    |

### Nguồn khác (tương lai)
- Nhiệm vụ (Quests)
- Sự kiện (Events)
- Hoàn thành thử thách (Challenges)

---

## 💻 API USAGE

### Tạo character với exp tracking
```python
from character_progression import CharacterProgression

prog = CharacterProgression(level=1)
# prog.current_exp = 0
# prog.exp_needed = 100
```

### Nhận exp và tự động level up
```python
result = prog.gain_exp(150)

# result = {
#     "exp_gained": 150,
#     "leveled_up": True,
#     "level_ups": [
#         {"level": 2, "gained_points": 5, "exp_needed": 125}
#     ],
#     "current_exp": 50,
#     "exp_needed": 125
# }
```

### Kiếm exp từ quái
```python
from currencies import earn_from_monster

reward = earn_from_monster(char.wallet, "hard", rng)
# reward = {"gold": 75, "exp": 120, ...}

exp_result = prog.gain_exp(reward['exp'])
if exp_result['leveled_up']:
    print(f"Level up! Now Lv{prog.level}")
```

### Áp dụng class bonuses khi level up
```python
if exp_result['leveled_up']:
    for lvl_data in exp_result['level_ups']:
        # Apply class bonuses (Tier2: +1, Tier3: +2)
        bonus = char.char_class.apply_level_bonus(prog)
        print(f"Level {lvl_data['level']}: {bonus['bonuses']}")
```

---

## 🧪 TESTING

### Test exp system
```bash
python test_exp_system.py
```

### Test integration với monsters
```bash
python test_exp_integration.py
```

---

## 🔄 TÍCH HỢP VỚI CÁC HỆ THỐNG KHÁC

### Character Progression
- ✅ Exp tracking (`current_exp`, `exp_needed`)
- ✅ Auto level-up với overflow
- ✅ Điểm phân phối (+5 per level)

### Class System
- ✅ Tier2 classes: +1 vigor/endurance/primary per level
- ✅ Tier3 classes: +2 vigor/endurance/primary per level
- ✅ Apply bonuses khi level up

### Currency System
- ✅ Monsters drop both gold và exp
- ✅ Difficulty tiers scale rewards

### Stats Display
- ✅ `get_info()` shows exp bar: `Exp: 50/125`

---

## 📝 LƯU Ý

1. **Manual level_up()**: Vẫn có thể dùng cho testing/admin, nhưng không nên dùng trong game flow bình thường. Dùng `gain_exp()` thay thế.

2. **Multiple level ups**: Hệ thống tự động xử lý khi gain một lượng exp lớn, có thể level up nhiều lần trong một lần `gain_exp()`.

3. **Class bonuses**: Phải gọi `apply_level_bonus()` sau mỗi level up để nhận bonuses từ class. Không tự động.

4. **Exp formula**: Công thức cố định, không thay đổi theo class hay race.

5. **Zero exp**: `gain_exp(0)` hoặc số âm không có tác dụng, return `leveled_up: False`.
