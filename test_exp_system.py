"""
Test Experience System: gain exp, level up with overflow, formula verification
"""

from character_progression import CharacterProgression

print("=" * 70)
print("EXPERIENCE SYSTEM TESTS")
print("=" * 70)

# Test 1: Basic level up exactly
print("\nTest 1: Gain exactly 100 exp at Lv1")
prog = CharacterProgression(level=1)
print(f"Start: Lv{prog.level}, {prog.current_exp}/{prog.exp_needed} exp")

result = prog.gain_exp(100)
print(f"Gained {result['exp_gained']} exp")
print(f"Leveled up: {result['leveled_up']}")
print(f"Result: Lv{prog.level}, {prog.current_exp}/{prog.exp_needed} exp")

# Test 2: Overflow exp
print("\n" + "=" * 70)
print("Test 2: Gain 150 exp at Lv1 (overflow 50)")
prog2 = CharacterProgression(level=1)
print(f"Start: Lv{prog2.level}, {prog2.current_exp}/{prog2.exp_needed} exp")

result2 = prog2.gain_exp(150)
print(f"Gained {result2['exp_gained']} exp")
print(f"Leveled up: {result2['leveled_up']}")
print(f"Level ups: {len(result2['level_ups'])}")
print(f"Result: Lv{prog2.level}, {prog2.current_exp}/{prog2.exp_needed} exp")
print(f"Expected: Lv2, 50/{prog2.exp_needed} exp")

# Test 3: Verify exp formula
print("\n" + "=" * 70)
print("Test 3: Exp formula verification")
print("Level  | Exp Needed")
print("-------|------------")
for lv in range(1, 11):
    exp = CharacterProgression._calculate_exp_needed_for_level(lv)
    print(f"Lv {lv:2d}  | {exp:8d}")

# Test 4: Multiple level ups in one gain
print("\n" + "=" * 70)
print("Test 4: Gain massive exp (multiple level ups)")
prog3 = CharacterProgression(level=1)
print(f"Start: Lv{prog3.level}, {prog3.current_exp}/{prog3.exp_needed} exp")

result3 = prog3.gain_exp(500)
print(f"Gained {result3['exp_gained']} exp")
print(f"Leveled up: {result3['leveled_up']}")
print(f"Number of level ups: {len(result3['level_ups'])}")
for i, lvl_up in enumerate(result3['level_ups']):
    print(f"  Level up {i+1}: Lv{lvl_up['level']}, exp_needed={lvl_up['exp_needed']}")
print(f"Final: Lv{prog3.level}, {prog3.current_exp}/{prog3.exp_needed} exp")

# Test 5: Gain exp without leveling
print("\n" + "=" * 70)
print("Test 5: Gain partial exp (no level up)")
prog4 = CharacterProgression(level=1)
print(f"Start: Lv{prog4.level}, {prog4.current_exp}/{prog4.exp_needed} exp")

result4 = prog4.gain_exp(50)
print(f"Gained {result4['exp_gained']} exp")
print(f"Leveled up: {result4['leveled_up']}")
print(f"Result: Lv{prog4.level}, {prog4.current_exp}/{prog4.exp_needed} exp")

# Gain more to level up
result4b = prog4.gain_exp(50)
print(f"Gained another {result4b['exp_gained']} exp")
print(f"Leveled up: {result4b['leveled_up']}")
print(f"Result: Lv{prog4.level}, {prog4.current_exp}/{prog4.exp_needed} exp")

# Test 6: Verify formula manually
print("\n" + "=" * 70)
print("Test 6: Manual formula verification")
print("Lv1→Lv2: 100 exp")
lv2_exp = 100
print(f"Lv2→Lv3: {lv2_exp} + 10 + ({lv2_exp} * 0.15) = {int(lv2_exp + 10 + (lv2_exp * 0.15))} exp")
lv3_exp = int(lv2_exp + 10 + (lv2_exp * 0.15))
print(f"Lv3→Lv4: {lv3_exp} + 10 + ({lv3_exp} * 0.15) = {int(lv3_exp + 10 + (lv3_exp * 0.15))} exp")

print("\n✅ Experience system tests completed!")
