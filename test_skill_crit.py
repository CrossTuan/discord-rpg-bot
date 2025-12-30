"""
Test để kiểm tra skill có chí mạng hay không
"""

import random


def test_skill_crit_in_code():
    print("=" * 60)
    print("KIỂM TRA SKILL CÓ CHÍ MẠNG HAY KHÔNG")
    print("=" * 60)
    
    # Đọc code từ combat.py để kiểm tra
    with open("combat.py", "r", encoding="utf-8") as f:
        combat_code = f.read()
    
    # Tìm dòng code về crit
    if "# Crit" in combat_code and "random.random() < 0.1" in combat_code:
        print("\n✅ SKILL CÓ THỂ CHÍ MẠNG!")
        print("\nCode hiện tại trong combat.py:")
        print("-" * 60)
        
        # Extract relevant lines
        lines = combat_code.split("\n")
        for i, line in enumerate(lines):
            if "# Crit" in line:
                # Print 5 lines around the crit code
                start = max(0, i-1)
                end = min(len(lines), i+5)
                for j in range(start, end):
                    print(lines[j])
                break
        
        print("-" * 60)
        print("\n📊 THỐNG KÊ:")
        print("  - Tỷ lệ chí mạng: 10% (cố định)")
        print("  - Sát thương chí mạng: x1.5 (cố định)")
        print("  - Hoặc crit guaranteed từ skill effects")
        
        print("\n⚠️ VẤN ĐỀ:")
        print("  - KHÔNG sử dụng crit_chance từ weapon")
        print("  - KHÔNG sử dụng crit_damage từ weapon")
        print("  - Tỷ lệ crit skill khác với tỷ lệ crit weapon")
        
        print("\n💡 WEAPON STATS (Ví dụ Rapier):")
        print("  - Crit Chance: 20%")
        print("  - Crit Damage: x1.5")
        print("  - Nhưng khi dùng skill → chỉ dùng 10% crit chance!")
        
        print("\n🔧 ĐỀ XUẤT CẢI THIỆN:")
        print("  1. Thêm weapon_stats vào Combatant")
        print("  2. Thay đổi dòng:")
        print("     if random.random() < 0.1:")
        print("     →")
        print("     if random.random() < weapon_stats.crit_chance:")
        print()
        print("  3. Thay đổi dòng:")
        print("     damage = int(damage * 1.5)")
        print("     →")
        print("     damage = int(damage * weapon_stats.crit_damage)")
        
        return True
    else:
        print("\n❌ SKILL KHÔNG CÓ CHÍ MẠNG")
        return False


def simulate_crit_rate():
    """Simulate 1000 skill uses để tính tỷ lệ crit thực tế"""
    print("\n" + "=" * 60)
    print("MÔ PHỎNG 1000 LẦN SỬ DỤNG SKILL")
    print("=" * 60)
    
    crit_count = 0
    total = 1000
    
    # Simulate crit với 10% chance
    for _ in range(total):
        if random.random() < 0.1:  # 10% crit như trong code
            crit_count += 1
    
    actual_rate = (crit_count / total) * 100
    
    print(f"\nKết quả: {crit_count}/{total} lần chí mạng")
    print(f"Tỷ lệ thực tế: {actual_rate:.1f}%")
    print(f"Tỷ lệ kỳ vọng: 10.0%")
    
    if 9.0 <= actual_rate <= 11.0:
        print("✅ Tỷ lệ crit phù hợp với code (10% ± 1%)")
    
    # So sánh với weapon
    print("\n" + "=" * 60)
    print("SO SÁNH VỚI WEAPON CRIT")
    print("=" * 60)
    print("\nNếu dùng Rapier (20% crit):")
    print(f"  - Đánh thường: ~200/1000 lần crit")
    print(f"  - Dùng skill: ~100/1000 lần crit")
    print(f"  - Chênh lệch: -100 lần crit!")
    
    print("\n⚠️ Skill KHÔNG hưởng lợi từ crit chance của weapon!")


if __name__ == "__main__":
    has_crit = test_skill_crit_in_code()
    
    if has_crit:
        simulate_crit_rate()
    
    print("\n" + "=" * 60)
    print("TÓM TẮT")
    print("=" * 60)
    print("✅ Skill CÓ THỂ chí mạng")
    print("❌ Nhưng KHÔNG tích hợp weapon crit stats")
    print("📌 Tỷ lệ crit cố định 10%, sát thương x1.5")
    print("💡 Cần cải thiện để skill sử dụng weapon stats")
    print("=" * 60)
    
    # Test với seed để đảm bảo có crit
    random.seed(1)  # Seed để có crit
if __name__ == "__main__":
    has_crit = test_skill_crit_in_code()
    
    if has_crit:
        simulate_crit_rate()
    
    print("\n" + "=" * 60)
    print("TÓM TẮT")
    print("=" * 60)
    print("✅ Skill CÓ THỂ chí mạng")
    print("❌ Nhưng KHÔNG tích hợp weapon crit stats")
    print("📌 Tỷ lệ crit cố định 10%, sát thương x1.5")
    print("💡 Cần cải thiện để skill sử dụng weapon stats")
    print("=" * 60)
