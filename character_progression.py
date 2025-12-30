"""
Character Progression System - Hệ thống chỉ số và level nhân vật
Quản lý: Level, Stat allocation (Vigor/Mind/Endurance/Lucky/STR/DEX/INT/FAI),
Scaling bonuses, Stamina, Drop rate
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple
from stats import CharacterStats


# ---------------------------------------------------------------------------
# Enums for Scaling Grades
# ---------------------------------------------------------------------------
class ScalingGrade(Enum):
    """6 mức scaling cho STR/DEX/INT/FAI"""
    E = "E"  # 0-25%
    D = "D"  # 26-40%
    C = "C"  # 41-55%
    B = "B"  # 56-70%
    A = "A"  # 71-85%
    S = "S"  # 86-100%

    @staticmethod
    def get_scaling_range(grade: 'ScalingGrade') -> Tuple[float, float]:
        """Lấy range % cho mỗi grade"""
        ranges = {
            ScalingGrade.E: (0.00, 0.25),
            ScalingGrade.D: (0.26, 0.40),
            ScalingGrade.C: (0.41, 0.55),
            ScalingGrade.B: (0.56, 0.70),
            ScalingGrade.A: (0.71, 0.85),
            ScalingGrade.S: (0.86, 1.00),
        }
        return ranges.get(grade, (0.0, 0.0))


# ---------------------------------------------------------------------------
# Character Progression
# ---------------------------------------------------------------------------
@dataclass
class CharacterProgression:
    """Hệ thống progression (level + stats distribution) của nhân vật"""
    
    # Level & Points
    level: int = 1
    total_points_available: int = 0  # Tổng điểm phân phối đã tích lũy (level-1) * 5
    
    # 8 Chỉ số chính
    vigor: int = 0      # +1: HP+5 +5%maxHP, DEF+1, RES+1
    mind: int = 0       # +1: MP+5 +5%maxMP, TS+1, RES+1
    endurance: int = 0  # +1: DEF+5, RES+2, Stamina+2
    lucky: int = 0      # +1: Status dmg+5, Drop%+0.5%, RES+5
    
    strength: int = 0   # Ảnh hưởng scaling vũ khí
    dexterity: int = 0  # Ảnh hưởng scaling vũ khí
    intelligence: int = 0  # Ảnh hưởng scaling vũ khí
    faith: int = 0      # Ảnh hưởng scaling vũ khí
    
    # Derived stats từ progression
    stamina: int = 0        # Từ endurance: endurance * 2
    drop_rate: float = 0.0  # Từ lucky: lucky * 0.5%
    status_damage: int = 0  # Từ lucky: lucky * 5
    
    # Experience system
    current_exp: int = 0    # Kinh nghiệm hiện tại
    exp_needed: int = 100   # Kinh nghiệm cần để lên level tiếp theo
    
    def __post_init__(self):
        """Khởi tạo total points và exp_needed"""
        self.total_points_available = (self.level - 1) * 5
        # Tính exp_needed dựa trên level hiện tại
        self.exp_needed = self._calculate_exp_needed_for_level(self.level + 1)

    # -----------------------------------------------------------------------
    # Experience & Level Up
    # -----------------------------------------------------------------------
    @staticmethod
    def _calculate_exp_needed_for_level(target_level: int) -> int:
        """Tính exp cần để đạt target_level từ level 1."""
        if target_level <= 1:
            return 0
        if target_level == 2:
            return 100
        # Tính lũy tiến từ level 2
        exp = 100
        for lv in range(2, target_level):
            exp = int(exp + 10 + (exp * 0.15))
        return exp
    
    def _level_up_internal(self) -> Dict:
        """Internal level up: +1 level, +5 điểm phân phối, cập nhật exp_needed"""
        self.level += 1
        old_points = self.total_points_available
        self.total_points_available = (self.level - 1) * 5
        gained_points = self.total_points_available - old_points
        
        # Cập nhật exp_needed cho level tiếp theo
        self.exp_needed = self._calculate_exp_needed_for_level(self.level + 1)
        
        return {
            "level": self.level,
            "gained_points": gained_points,
            "total_available": self.total_points_available,
            "exp_needed": self.exp_needed
        }
    
    def level_up(self) -> Dict:
        """Manual level up (for testing/admin). Normally use gain_exp()."""
        return self._level_up_internal()
    
    def gain_exp(self, amount: int) -> Dict:
        """Nhận exp và tự động level up nếu đủ điều kiện. Xử lý overflow."""
        if amount <= 0:
            return {"exp_gained": 0, "leveled_up": False, "current_exp": self.current_exp, "exp_needed": self.exp_needed}
        
        self.current_exp += amount
        level_ups = []
        
        # Loop để xử lý multiple level-ups nếu exp quá nhiều
        while self.current_exp >= self.exp_needed:
            overflow = self.current_exp - self.exp_needed
            self.current_exp = 0  # Reset về 0
            level_result = self._level_up_internal()
            level_ups.append(level_result)
            self.current_exp = overflow  # Cộng phần dư
        
        return {
            "exp_gained": amount,
            "leveled_up": len(level_ups) > 0,
            "level_ups": level_ups,
            "current_exp": self.current_exp,
            "exp_needed": self.exp_needed
        }

    # -----------------------------------------------------------------------
    # Stat Allocation
    # -----------------------------------------------------------------------
    def allocate_stat(self, stat_name: str, amount: int) -> Dict:
        """Phân phối điểm vào 1 chỉ số"""
        valid_stats = ["vigor", "mind", "endurance", "lucky", 
                      "strength", "dexterity", "intelligence", "faith"]
        
        if stat_name not in valid_stats:
            return {"error": f"Invalid stat: {stat_name}"}
        
        if amount < 0:
            return {"error": "Amount must be positive"}
        
        if amount > self.total_points_available:
            return {"error": f"Not enough points. Available: {self.total_points_available}"}
        
        # Phân phối
        current = getattr(self, stat_name)
        setattr(self, stat_name, current + amount)
        self.total_points_available -= amount
        
        # Cập nhật derived stats
        self._update_derived_stats()
        
        return {
            "stat": stat_name,
            "added": amount,
            "new_total": getattr(self, stat_name),
            "points_remaining": self.total_points_available
        }

    def _update_derived_stats(self):
        """Cập nhật các chỉ số derived từ base stats"""
        self.stamina = self.endurance * 2
        self.drop_rate = self.lucky * 0.005  # 0.5% per lucky
        self.status_damage = self.lucky * 5

    # -----------------------------------------------------------------------
    # Scaling Calculation for Weapons
    # -----------------------------------------------------------------------
    @staticmethod
    def get_scaling_bonus(stat_value: int, grade: ScalingGrade) -> float:
        """Tính scaling bonus từ stat value và grade"""
        min_pct, max_pct = ScalingGrade.get_scaling_range(grade)
        # Lấy midpoint của range
        avg_pct = (min_pct + max_pct) / 2
        return stat_value * avg_pct

    # -----------------------------------------------------------------------
    # Apply Progression Bonuses to CharacterStats
    # -----------------------------------------------------------------------
    def apply_to_character_stats(self, character: CharacterStats) -> Dict:
        """Áp dụng progression bonuses vào character stats"""
        report = {
            "vigor_bonus": {},
            "mind_bonus": {},
            "endurance_bonus": {},
            "lucky_bonus": {},
        }

        # Vigor: +1 → HP+5 +5%maxHP, DEF+1, RES+1
        vigor_hp = self.vigor * 5
        vigor_def = self.vigor * 1
        vigor_res = self.vigor * 1
        
        character.max_hp += vigor_hp
        character.hp += vigor_hp  # Cộng thêm vào HP hiện tại
        character.max_hp = int(character.max_hp * (1 + self.vigor * 0.05))  # +5% max HP
        character.defense += vigor_def
        # Cộng vào RES vật lý và hiệu ứng cơ bản (combo sẽ tự tính = tổng cơ bản)
        for res_attr in ["resistance_slash", "resistance_impact", "resistance_pierce",
                "resistance_fire", "resistance_poison", "resistance_electric", 
                "resistance_frost"]:
            current = getattr(character, res_attr, 0)
            setattr(character, res_attr, current + vigor_res)
        
        report["vigor_bonus"] = {
            "hp_flat": vigor_hp,
            "hp_percent": f"+5% ({int(vigor_hp * 0.05)})",
            "def": vigor_def,
            "all_resistance": vigor_res
        }

        # Mind: +1 → MP+5 +5%maxMP, TS+1, RES+1
        mind_mp = self.mind * 5
        mind_ts = self.mind * 1
        mind_res = self.mind * 1
        
        character.max_mp += mind_mp
        character.mp += mind_mp
        character.max_mp = int(character.max_mp * (1 + self.mind * 0.05))  # +5% max MP
        character.temporary_shield += mind_ts
        # Cộng vào RES vật lý và hiệu ứng cơ bản
        for res_attr in ["resistance_slash", "resistance_impact", "resistance_pierce",
                "resistance_fire", "resistance_poison", "resistance_electric", 
                "resistance_frost"]:
            current = getattr(character, res_attr, 0)
            setattr(character, res_attr, current + mind_res)
        
        report["mind_bonus"] = {
            "mp_flat": mind_mp,
            "mp_percent": f"+5% ({int(mind_mp * 0.05)})",
            "ts": mind_ts,
            "all_resistance": mind_res
        }

        # Endurance: +1 → DEF+5, RES+2, Stamina+2
        endurance_def = self.endurance * 5
        endurance_res = self.endurance * 2
        
        character.defense += endurance_def
        # Cộng vào RES vật lý và hiệu ứng cơ bản
        for res_attr in ["resistance_slash", "resistance_impact", "resistance_pierce",
                "resistance_fire", "resistance_poison", "resistance_electric", 
                "resistance_frost"]:
            current = getattr(character, res_attr, 0)
            setattr(character, res_attr, current + endurance_res)
        
        report["endurance_bonus"] = {
            "def": endurance_def,
            "all_resistance": endurance_res,
            "stamina": self.stamina
        }

        # Lucky: +1 → Status dmg+5, Drop%+0.5%, RES+5
        lucky_status = self.lucky * 5
        lucky_drop = self.lucky * 0.005
        lucky_res = self.lucky * 5
        
        # Status damage được lưu trữ nhưng không apply trực tiếp vào character
        # (nó được dùng khi tính toán effect stacking)
        # Cộng vào tất cả resistances
        for res_attr in ["resistance_slash", "resistance_impact", "resistance_pierce",
                        "resistance_fire", "resistance_poison", "resistance_electric", 
                        "resistance_frost", "resistance_toxic", "resistance_radiation",
                        "resistance_blast", "resistance_corrosive", "resistance_frostbite",
                        "resistance_paralysis"]:
            current = getattr(character, res_attr, 0)
            setattr(character, res_attr, current + lucky_res)
        
        report["lucky_bonus"] = {
            "status_damage": lucky_status,
            "drop_rate": f"+{lucky_drop*100:.1f}%",
            "all_resistance": lucky_res
        }

        return report

    # -----------------------------------------------------------------------
    # Get Info
    # -----------------------------------------------------------------------
    def get_info(self) -> str:
        """Lấy thông tin progression"""
        info = f"""
╔═══════════════════════════════╗
║    THÔNG TIN PROGRESSION      ║
╚═══════════════════════════════╝

📊 Level: {self.level}
⭐ Exp: {self.current_exp}/{self.exp_needed}
💎 Điểm phân phối còn lại: {self.total_points_available}

**CHỈ SỐ CƠ BẢN:**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🛡️  Vigor:      {self.vigor}
🧠 Mind:        {self.mind}
💪 Endurance:   {self.endurance}
🍀 Lucky:       {self.lucky}

**CHỈ SỐ SCALING (Vũ Khí):**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚔️  Strength:    {self.strength}
🎯 Dexterity:   {self.dexterity}
✨ Intelligence: {self.intelligence}
✝️  Faith:       {self.faith}

**DERIVED STATS:**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚡ Stamina:      {self.stamina}
🎁 Drop Rate:    +{self.drop_rate*100:.1f}%
💔 Status Dmg:   +{self.status_damage}
"""
        return info

    def __str__(self) -> str:
        return self.get_info()


# ---------------------------------------------------------------------------
# Weapon Scaling Application
# ---------------------------------------------------------------------------
@dataclass
class WeaponScalingStats:
    """Chứa thông tin scaling của vũ khí"""
    strength_grade: Optional[ScalingGrade] = None
    dexterity_grade: Optional[ScalingGrade] = None
    intelligence_grade: Optional[ScalingGrade] = None
    faith_grade: Optional[ScalingGrade] = None


def calculate_weapon_attack_with_scaling(
    base_attack_split: Dict[str, float],  # {slash: 80, fire: 20, ...}
    scaling_stats: WeaponScalingStats,
    progression: CharacterProgression
) -> Dict[str, float]:
    """
    Tính attack damage từ base attack + scaling.
    
    Example:
    - Base: {slash: 80, impact: 10, pierce: 10} (total 100)
    - Scaling: STR C (45%), DEX C (50%), INT E (0%), FAI E (0%)
    - Progression: STR 100, DEX 50, INT 20, FAI 30
    
    Result:
    - STR bonus: 100 * 0.45 = 45
    - DEX bonus: 50 * 0.50 = 25
    - Tổng: base 100 + 45 + 25 = 170
    - Split: {slash: 136, impact: 17, pierce: 17} (proportional)
    """
    
    # Tính scaling bonuses
    scaling_bonuses = {}
    if scaling_stats.strength_grade:
        scaling_bonuses["strength"] = CharacterProgression.get_scaling_bonus(
            progression.strength, scaling_stats.strength_grade
        )
    if scaling_stats.dexterity_grade:
        scaling_bonuses["dexterity"] = CharacterProgression.get_scaling_bonus(
            progression.dexterity, scaling_stats.dexterity_grade
        )
    if scaling_stats.intelligence_grade:
        scaling_bonuses["intelligence"] = CharacterProgression.get_scaling_bonus(
            progression.intelligence, scaling_stats.intelligence_grade
        )
    if scaling_stats.faith_grade:
        scaling_bonuses["faith"] = CharacterProgression.get_scaling_bonus(
            progression.faith, scaling_stats.faith_grade
        )
    
    # Tính base attack total
    base_total = sum(base_attack_split.values())
    
    # Tính scaling bonus total
    scaling_total = sum(scaling_bonuses.values())
    
    # Tính final attack total
    final_total = base_total + scaling_total
    
    # Proportionally distribute scaling bonus đó theo base distribution
    result = base_attack_split.copy()
    if base_total > 0 and scaling_total > 0:
        for damage_type in result:
            proportion = result[damage_type] / base_total
            result[damage_type] += scaling_total * proportion
    
    return {
        "base_total": base_total,
        "scaling_bonuses": scaling_bonuses,
        "scaling_total": scaling_total,
        "final_total": final_total,
        "damage_split": result,
        "base_split": base_attack_split
    }


# ---------------------------------------------------------------------------
# Example/Test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Tạo progression mới
    prog = CharacterProgression(level=1)
    
    print(prog)
    print()
    
    # Level up
    for _ in range(10):
        prog.level_up()
    
    print(f"After 10 level ups: {prog.level}, Points: {prog.total_points_available}")
    print()
    
    # Phân phối stats
    prog.allocate_stat("vigor", 10)
    prog.allocate_stat("strength", 20)
    prog.allocate_stat("dexterity", 15)
    
    print(prog)
    print()
    
    # Test weapon scaling
    print("=== WEAPON SCALING EXAMPLE ===\n")
    
    base_attack = {
        "slash": 80,
        "impact": 10,
        "pierce": 10
    }
    
    scaling = WeaponScalingStats(
        strength_grade=ScalingGrade.C,
        dexterity_grade=ScalingGrade.C,
        intelligence_grade=ScalingGrade.E,
        faith_grade=ScalingGrade.E
    )
    
    result = calculate_weapon_attack_with_scaling(base_attack, scaling, prog)
    
    print(f"Base Attack: {base_attack} (total: {result['base_total']})")
    print(f"Scaling Bonuses: {result['scaling_bonuses']}")
    print(f"Scaling Total: +{result['scaling_total']:.1f}")
    print(f"Final Total: {result['final_total']:.1f}")
    print(f"Damage Split: {result['damage_split']}")
