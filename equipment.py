"""
Equipment system for RPG Discord Bot
Hệ thống trang bị với chỉ số cơ bản, bonus, và phẩm chất
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import random


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------
class Rarity(Enum):
    """Phẩm chất trang bị"""
    COMMON = "common"          # Trắng - 0%
    UNCOMMON = "uncommon"      # Lục - +10%
    RARE = "rare"              # Lam - +30%
    EPIC = "epic"              # Tím - +80%
    LEGENDARY = "legendary"    # Vàng - +200%
    UNIQUE = "unique"          # Đỏ - +250%


class EquipmentType(Enum):
    """Loại trang bị"""
    WEAPON = "weapon"          # Vũ khí có thể gắn rune
    CORE = "core"              # Cốt lõi - chứa tất cả chỉ số cơ bản
    CHEST = "chest"            # Giáp ngực - HP, Def, Res
    HELM = "helm"              # Giáp mũ - MP, TS, Res
    GLOVES = "gloves"          # Giáp tay - Def, %ATK
    BOOTS = "boots"            # Giáp chân - TS, Speed
    NECKLACE = "necklace"      # Vòng cổ (2x) - chỉ bonus
    RING = "ring"              # Nhẫn (2x) - chỉ bonus


class BonusType(Enum):
    """Loại chỉ số bonus"""
    # Chung
    HP_PERCENT = "hp_percent"      # +%HP
    HP_FLAT = "hp_flat"            # +HP
    MP_PERCENT = "mp_percent"      # +%MP
    MP_FLAT = "mp_flat"            # +MP
    DEF_PERCENT = "def_percent"    # +%Def
    DEF_FLAT = "def_flat"          # +Def
    TS_FLAT = "ts_flat"            # +TS (Temporary Shield)
    SPEED_FLAT = "speed_flat"      # +Speed
    RES_FLAT = "res_flat"          # +Res (generic, dùng tùy loại)
    STAT_FLAT = "stat_flat"        # +1 chỉ số cụ thể trong hệ thống chỉ số (spec sau)

    # Riêng trang sức
    LOOT_PERCENT = "loot_percent"  # +%loot
    REFLECT_DAMAGE = "reflect_dmg" # +phản sát thương (1-10%)
    EFFECT_STACK = "effect_stack"  # +1 stack hiệu ứng


# ---------------------------------------------------------------------------
# Stat Bonus
# ---------------------------------------------------------------------------
@dataclass
class StatBonus:
    """Một bonus chỉ số"""
    bonus_type: BonusType
    amount: float = 0.0
    effect_name: Optional[str] = None  # Khi bonus_type = EFFECT_STACK, chứa tên hiệu ứng

    def __str__(self) -> str:
        if self.bonus_type == BonusType.EFFECT_STACK:
            return f"+1 stack {self.effect_name}"
        elif self.bonus_type in (BonusType.HP_PERCENT, BonusType.MP_PERCENT, 
                                  BonusType.DEF_PERCENT, BonusType.LOOT_PERCENT):
            return f"{self.bonus_type.value}: +{self.amount*100:.0f}%"
        else:
            return f"{self.bonus_type.value}: +{self.amount:.0f}"


# ---------------------------------------------------------------------------
# Equipment Stat Base
# ---------------------------------------------------------------------------
EQUIPMENT_BASE_STATS = {
    EquipmentType.CORE: {
        # Core chứa tất cả chỉ số cơ bản
        "hp": 100,
        "mp": 100,
        "def": 0,
        "ts": 0,
        "speed": 100,
        "resistance_slash": 0,
        "resistance_impact": 0,
        "resistance_pierce": 0,
        "resistance_fire": 0,
        "resistance_poison": 0,
        "resistance_electric": 0,
        "resistance_frost": 0,
    },
    EquipmentType.CHEST: {
        "hp": 60,
        "def": 15,
        "resistance_flat": 20,  # Cộng chung cho tất cả kháng
    },
    EquipmentType.HELM: {
        "mp": 40,
        "ts": 10,
        "resistance_flat": 20,
    },
    EquipmentType.GLOVES: {
        "def": 20,
        "atk_percent": 0.15,  # +15% tấn công
    },
    EquipmentType.BOOTS: {
        "ts": 15,
        "speed": 30,
    },
    # Trang sức không có chỉ số cơ bản
}


# ---------------------------------------------------------------------------
# Equipment class
# ---------------------------------------------------------------------------
@dataclass
class Equipment:
    """Một trang bị"""
    equipment_type: EquipmentType
    rarity: Rarity = Rarity.COMMON
    level: int = 1  # Level 1-50
    name: str = ""
    
    # Chỉ số cơ bản (từ level-based generation)
    base_stats: Dict[str, float] = field(default_factory=dict)
    
    # Bonus chỉ số
    bonuses: List[StatBonus] = field(default_factory=list)
    
    # RNG để roll random stats
    rng: random.Random = field(default_factory=random.Random)

    def __post_init__(self):
        """Khởi tạo base_stats nếu chưa có"""
        if not self.base_stats:
            self.base_stats = self._generate_base_stats_by_level()
        if not self.name:
            self.name = f"Lv{self.level} {self.rarity.value.capitalize()} {self.equipment_type.value.capitalize()}"

    # ------------------------------------------------------------------
    # Rarity multiplier
    # ------------------------------------------------------------------
    @staticmethod
    def get_rarity_multiplier(rarity: Rarity) -> float:
        """Lấy multiplier chỉ số cơ bản theo phẩm chất"""
        multipliers = {
            Rarity.COMMON: 1.0,
            Rarity.UNCOMMON: 1.1,
            Rarity.RARE: 1.3,
            Rarity.EPIC: 1.8,
            Rarity.LEGENDARY: 3.0,
            Rarity.UNIQUE: 3.5,
        }
        return multipliers.get(rarity, 1.0)

    @staticmethod
    def get_bonus_count(rarity: Rarity) -> int:
        """Lấy số lượng bonus slot theo phẩm chất"""
        counts = {
            Rarity.COMMON: 0,
            Rarity.UNCOMMON: 1,
            Rarity.RARE: 2,
            Rarity.EPIC: 3,
            Rarity.LEGENDARY: 5,
            Rarity.UNIQUE: 5,
        }
        return counts.get(rarity, 0)

    # ------------------------------------------------------------------
    # Level-based base stat generation
    # ------------------------------------------------------------------
    def _generate_base_stats_by_level(self) -> Dict[str, float]:
        """Tạo chỉ số cơ bản dựa trên level và loại trang bị"""
        stats = {}
        lv = self.level
        rng = self.rng

        # Xác định range dựa trên level
        def get_range(lv: int, tier1: Tuple, tier2: Tuple, tier3: Tuple, tier4: Tuple, tier5: Tuple):
            if 1 <= lv <= 10:
                return tier1
            elif 11 <= lv <= 20:
                return tier2
            elif 21 <= lv <= 30:
                return tier3
            elif 31 <= lv <= 40:
                return tier4
            else:  # 41-50
                return tier5

        if self.equipment_type == EquipmentType.CORE:
            # Core chứa tất cả chỉ số cơ bản (không thay đổi theo level trong spec)
            stats = {
                "hp": 100,
                "mp": 100,
                "def": 0,
                "ts": 0,
                "speed": 100,
                "resistance_slash": 0,
                "resistance_impact": 0,
                "resistance_pierce": 0,
                "resistance_fire": 0,
                "resistance_poison": 0,
                "resistance_electric": 0,
                "resistance_frost": 0,
            }
        elif self.equipment_type == EquipmentType.CHEST:
            # Giáp ngực: HP, Def, Res
            hp_range = get_range(lv,
                (1, 10, 90, 100),      # lv 1-10: min_start, min_end, max_start, max_end
                (100, 120, 270, 300),  # lv 11-20
                (300, 330, 550, 600),  # lv 21-30
                (600, 650, 900, 1000), # lv 31-40
                (1000, 1200, 1800, 2000) # lv 41-50
            )
            def_range = get_range(lv,
                (1, 2, 10, 12),
                (12, 15, 27, 30),
                (30, 33, 55, 60),
                (60, 72, 90, 100),
                (100, 115, 180, 200)
            )
            res_range = get_range(lv,
                (1, 2, 10, 12),
                (12, 15, 27, 30),
                (30, 33, 55, 60),
                (60, 72, 90, 100),
                (100, 115, 180, 200)
            )
            # Interpolate trong range dựa trên level
            stats["hp"] = self._interpolate_stat(lv, *hp_range, rng)
            stats["def"] = self._interpolate_stat(lv, *def_range, rng)
            stats["resistance_flat"] = self._interpolate_stat(lv, *res_range, rng)

        elif self.equipment_type == EquipmentType.HELM:
            # Giáp mũ: TS, MP, Res
            ts_range = get_range(lv,
                (1, 10, 90, 100),
                (100, 120, 270, 300),
                (300, 330, 550, 600),
                (600, 650, 900, 1000),
                (1000, 1200, 1800, 2000)
            )
            mp_range = get_range(lv,
                (1, 2, 10, 12),
                (12, 15, 27, 30),
                (30, 33, 55, 60),
                (60, 72, 90, 100),
                (100, 115, 180, 200)
            )
            res_range = get_range(lv,
                (1, 2, 10, 12),
                (12, 15, 27, 30),
                (30, 33, 55, 60),
                (60, 72, 90, 100),
                (100, 115, 180, 200)
            )
            stats["ts"] = self._interpolate_stat(lv, *ts_range, rng)
            stats["mp"] = self._interpolate_stat(lv, *mp_range, rng)
            stats["resistance_flat"] = self._interpolate_stat(lv, *res_range, rng)

        elif self.equipment_type == EquipmentType.GLOVES:
            # Giáp tay: Def, %ATK
            def_range = get_range(lv,
                (1, 2, 10, 12),
                (12, 15, 27, 30),
                (30, 33, 55, 60),
                (60, 72, 90, 100),
                (100, 115, 180, 200)
            )
            atk_range = get_range(lv,
                (0.01, 0.02, 0.02, 0.03),  # 1-2% -> 2-3%
                (0.03, 0.05, 0.05, 0.07),  # 3-5% -> 5-7%
                (0.06, 0.09, 0.08, 0.11),  # 6-9% -> 8-11%
                (0.10, 0.14, 0.12, 0.16),  # 10-14% -> 12-16%
                (0.16, 0.21, 0.18, 0.23)   # 16-21% -> 18-23%
            )
            stats["def"] = self._interpolate_stat(lv, *def_range, rng)
            stats["atk_percent"] = self._interpolate_stat(lv, *atk_range, rng)

        elif self.equipment_type == EquipmentType.BOOTS:
            # Giáp chân: TS, Speed
            ts_range = get_range(lv,
                (1, 2, 10, 12),
                (12, 15, 27, 30),
                (30, 33, 55, 60),
                (60, 72, 90, 100),
                (100, 115, 180, 200)
            )
            spd_range = get_range(lv,
                (1, 2, 10, 12),
                (12, 15, 27, 30),
                (30, 33, 55, 60),
                (60, 72, 90, 100),
                (100, 115, 180, 200)
            )
            stats["ts"] = self._interpolate_stat(lv, *ts_range, rng)
            stats["speed"] = self._interpolate_stat(lv, *spd_range, rng)

        # Trang sức không có chỉ số cơ bản
        return stats

    def _interpolate_stat(self, lv: int, min_lv_start: float, max_lv_start: float, 
                         min_lv_end: float, max_lv_end: float, rng: random.Random) -> float:
        """
        Nội suy stat dựa trên level trong tier range.
        
        Format: (min_lv_start, max_lv_start, min_lv_end, max_lv_end)
        Ví dụ: (1, 10, 90, 100) nghĩa là:
        - Lv 1: random(1, 10)
        - Lv 10: random(90, 100)
        - Lv 2-9: scale tuyến tính
        """
        # Xác định tier
        if 1 <= lv <= 10:
            tier_min, tier_max = 1, 10
        elif 11 <= lv <= 20:
            tier_min, tier_max = 11, 20
        elif 21 <= lv <= 30:
            tier_min, tier_max = 21, 30
        elif 31 <= lv <= 40:
            tier_min, tier_max = 31, 40
        else:
            tier_min, tier_max = 41, 50

        # Tính ratio của level trong tier (0.0 tại tier_min, 1.0 tại tier_max)
        tier_progress = (lv - tier_min) / (tier_max - tier_min)

        # Nội suy min và max: từ lv_start -> lv_end
        min_val = min_lv_start + (min_lv_end - min_lv_start) * tier_progress
        max_val = max_lv_start + (max_lv_end - max_lv_start) * tier_progress

        # Random trong range
        if isinstance(min_lv_start, int) and isinstance(max_lv_start, int):
            return rng.randint(int(min_val), int(max_val))
        else:
            return rng.uniform(min_val, max_val)

    # ------------------------------------------------------------------
    # Bonus generation
    # ------------------------------------------------------------------
    def _random_bonus(self, is_jewelry: bool = False, existing_bonuses: List[StatBonus] = None) -> StatBonus:
        """Tạo một random bonus với constraint theo level và uniqueness"""
        existing_bonuses = existing_bonuses or []
        lv = self.level
        rng = self.rng

        # Xác định range dựa trên level
        if 1 <= lv <= 10:
            percent_range = (0.01, 0.20)
            stat_range = (1, 2)
            hp_mp_range = (5, 20)
            def_res_range = (1, 3)
        elif 11 <= lv <= 20:
            percent_range = (0.05, 0.20)
            stat_range = (2, 3)
            hp_mp_range = (100, 200)
            def_res_range = (10, 20)
        elif 21 <= lv <= 30:
            percent_range = (0.10, 0.25)
            stat_range = (5, 10)
            hp_mp_range = (300, 500)
            def_res_range = (30, 50)
        elif 31 <= lv <= 40:
            percent_range = (0.10, 0.25)
            stat_range = (10, 20)
            hp_mp_range = (600, 1000)
            def_res_range = (60, 100)
        else:  # 41-50
            percent_range = (0.15, 0.30)
            stat_range = (15, 25)
            hp_mp_range = (1000, 2000)
            def_res_range = (100, 200)

        # Các bonus cố định (max 1 per equipment)
        special_bonuses = [BonusType.LOOT_PERCENT, BonusType.REFLECT_DAMAGE, BonusType.EFFECT_STACK]
        used_specials = [b.bonus_type for b in existing_bonuses if b.bonus_type in special_bonuses]

        common_bonuses = [
            BonusType.HP_PERCENT,
            BonusType.HP_FLAT,
            BonusType.MP_PERCENT,
            BonusType.MP_FLAT,
            BonusType.DEF_PERCENT,
            BonusType.DEF_FLAT,
            BonusType.TS_FLAT,
            BonusType.STAT_FLAT,
            BonusType.RES_FLAT,
            BonusType.SPEED_FLAT,
        ]

        # Jewelry có thêm special bonuses
        if is_jewelry:
            available_specials = [s for s in special_bonuses if s not in used_specials]
            choice_pool = common_bonuses + available_specials
        else:
            choice_pool = common_bonuses

        bonus_type = rng.choice(choice_pool)

        # Tạo giá trị theo level range
        if bonus_type == BonusType.HP_PERCENT:
            amount = rng.uniform(*percent_range)
        elif bonus_type == BonusType.HP_FLAT:
            amount = rng.randint(*hp_mp_range)
        elif bonus_type == BonusType.MP_PERCENT:
            amount = rng.uniform(*percent_range)
        elif bonus_type == BonusType.MP_FLAT:
            amount = rng.randint(*hp_mp_range)
        elif bonus_type == BonusType.DEF_PERCENT:
            amount = rng.uniform(*percent_range)
        elif bonus_type == BonusType.DEF_FLAT:
            amount = rng.randint(*def_res_range)
        elif bonus_type == BonusType.TS_FLAT:
            amount = rng.randint(*hp_mp_range)
        elif bonus_type == BonusType.STAT_FLAT:
            amount = rng.randint(*stat_range)
        elif bonus_type == BonusType.RES_FLAT:
            amount = rng.randint(*def_res_range)
        elif bonus_type == BonusType.SPEED_FLAT:
            amount = rng.randint(*def_res_range)
        elif bonus_type == BonusType.LOOT_PERCENT:
            amount = rng.uniform(0.01, 0.10)  # 1-10% (cố định)
        elif bonus_type == BonusType.REFLECT_DAMAGE:
            amount = rng.uniform(0.01, 0.10)  # 1-10% (cố định)
        elif bonus_type == BonusType.EFFECT_STACK:
            # Chọn effect chưa có trong existing bonuses
            effects = ["slash", "impact", "pierce", "fire", "poison", "electric", "frost", 
                      "toxic", "radiation", "blast", "corrosive", "frostbite", "paralysis"]
            used_effects = [b.effect_name for b in existing_bonuses if b.bonus_type == BonusType.EFFECT_STACK]
            available_effects = [e for e in effects if e not in used_effects]
            if available_effects:
                effect_name = rng.choice(available_effects)
                return StatBonus(bonus_type=bonus_type, amount=1.0, effect_name=effect_name)
            else:
                # Nếu hết effect, fallback sang bonus khác
                return self._random_bonus(is_jewelry, existing_bonuses)
        else:
            amount = 0.0

        return StatBonus(bonus_type=bonus_type, amount=amount)

    def generate_bonuses(self):
        """Tạo random bonuses theo phẩm chất với uniqueness constraints"""
        is_jewelry = self.equipment_type in (EquipmentType.NECKLACE, EquipmentType.RING)
        bonus_count = self.get_bonus_count(self.rarity)
        self.bonuses = []
        for _ in range(bonus_count):
            bonus = self._random_bonus(is_jewelry, self.bonuses)
            self.bonuses.append(bonus)

    # ------------------------------------------------------------------
    # Stat application
    # ------------------------------------------------------------------
    def apply_to_character(self, character) -> Dict:
        """Áp dụng chỉ số trang bị vào nhân vật"""
        from stats import CharacterStats
        if not isinstance(character, CharacterStats):
            return {"error": "Invalid character"}

        mult = self.get_rarity_multiplier(self.rarity)
        applied = {"equipment": self.name, "stats": {}, "bonuses": []}

        # Áp dụng base stats
        for stat_name, value in self.base_stats.items():
            scaled = int(value * mult)
            if stat_name == "hp":
                character.max_hp += scaled
                character.hp += scaled
                applied["stats"]["hp"] = scaled
            elif stat_name == "mp":
                character.max_mp += scaled
                character.mp += scaled
                applied["stats"]["mp"] = scaled
            elif stat_name == "def":
                character.defense += scaled
                applied["stats"]["def"] = scaled
            elif stat_name == "ts":
                character.temporary_shield += scaled
                applied["stats"]["ts"] = scaled
            elif stat_name == "speed":
                character.speed += scaled
                applied["stats"]["speed"] = scaled
            elif stat_name == "atk_percent":
                # Lưu ý: +%ATK chỉ áp dụng khi tính sát thương; ở đây ghi nhận
                applied["stats"]["atk_percent"] = value
            elif stat_name.startswith("resistance_"):
                res_type = stat_name.replace("resistance_", "")
                current = getattr(character, f"resistance_{res_type}", 0)
                current += scaled
                setattr(character, f"resistance_{res_type}", current)
                applied["stats"][stat_name] = scaled
            elif stat_name == "resistance_flat":
                # Thêm chung cho tất cả kháng
                for res_attr in ["resistance_slash", "resistance_impact", "resistance_pierce",
                               "resistance_fire", "resistance_poison", "resistance_electric", "resistance_frost"]:
                    current = getattr(character, res_attr, 0)
                    setattr(character, res_attr, current + scaled)
                applied["stats"]["all_resistance"] = scaled

        # Áp dụng bonuses
        for bonus in self.bonuses:
            if bonus.bonus_type == BonusType.HP_PERCENT:
                boost = int(character.max_hp * bonus.amount)
                character.max_hp += boost
                character.hp += boost
            elif bonus.bonus_type == BonusType.HP_FLAT:
                character.hp += int(bonus.amount)
                character.max_hp += int(bonus.amount)
            elif bonus.bonus_type == BonusType.MP_PERCENT:
                boost = int(character.max_mp * bonus.amount)
                character.max_mp += boost
                character.mp += boost
            elif bonus.bonus_type == BonusType.MP_FLAT:
                character.mp += int(bonus.amount)
                character.max_mp += int(bonus.amount)
            elif bonus.bonus_type == BonusType.DEF_PERCENT:
                boost = int(character.defense * bonus.amount)
                character.defense += boost
            elif bonus.bonus_type == BonusType.DEF_FLAT:
                character.defense += int(bonus.amount)
            elif bonus.bonus_type == BonusType.TS_FLAT:
                character.temporary_shield += int(bonus.amount)
            elif bonus.bonus_type == BonusType.STAT_FLAT:
                # TODO: Cộng vào 1 chỉ số cụ thể trong hệ thống chỉ số (chờ spec)
                # Placeholder hiện tại: cộng vào def/speed
                character.defense += int(bonus.amount)
                character.speed += int(bonus.amount)
            elif bonus.bonus_type == BonusType.RES_FLAT:
                # Cộng chung cho tất cả kháng
                for res_attr in ["resistance_slash", "resistance_impact", "resistance_pierce",
                               "resistance_fire", "resistance_poison", "resistance_electric", "resistance_frost"]:
                    current = getattr(character, res_attr, 0)
                    setattr(character, res_attr, current + int(bonus.amount))
            elif bonus.bonus_type == BonusType.SPEED_FLAT:
                character.speed += int(bonus.amount)
            # Các bonus khác (LOOT, REFLECT, EFFECT_STACK) được quản lý riêng khi cần dùng

            applied["bonuses"].append(str(bonus))

        return applied

    def get_info(self) -> str:
        """Lấy thông tin trang bị"""
        info = f"""
╔═══════════════════════════════╗
║       THÔNG TIN TRANG BỊ      ║
╚═══════════════════════════════╝

📌 Tên:       {self.name}
🔢 Level:     {self.level}
⭐ Phẩm chất: {self.rarity.value.upper()}
🎯 Loại:      {self.equipment_type.value}

**Chỉ Số Cơ Bản:**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        mult = self.get_rarity_multiplier(self.rarity)
        for stat_name, value in self.base_stats.items():
            scaled = value * mult
            if stat_name == "atk_percent":
                info += f"{stat_name}: {scaled*100:.1f}%\n"
            elif isinstance(scaled, float) and scaled != int(scaled):
                info += f"{stat_name}: {scaled:.1f}\n"
            else:
                info += f"{stat_name}: {int(scaled)}\n"

        info += "\n**Chỉ Số Bonus:**\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        if self.bonuses:
            for bonus in self.bonuses:
                info += f"• {bonus}\n"
        else:
            info += "(Không có)\n"

        return info

    def __str__(self) -> str:
        return self.get_info()


# ---------------------------------------------------------------------------
# Equipment Set
# ---------------------------------------------------------------------------
@dataclass
class EquipmentSet:
    """Bộ trang bị hoàn chỉnh của một nhân vật"""
    core: Optional[Equipment] = None
    chest: Optional[Equipment] = None
    helm: Optional[Equipment] = None
    gloves: Optional[Equipment] = None
    boots: Optional[Equipment] = None
    necklace_1: Optional[Equipment] = None
    necklace_2: Optional[Equipment] = None
    ring_1: Optional[Equipment] = None
    ring_2: Optional[Equipment] = None

    # Theo dõi effect stack tăng per turn (max 1 lần per effect per turn)
    effect_stack_bonus: Dict[str, int] = field(default_factory=dict)  # {effect_name: +count}

    def get_all_equipment(self) -> List[Optional[Equipment]]:
        """Lấy tất cả trang bị"""
        return [
            self.core, self.chest, self.helm, self.gloves, self.boots,
            self.necklace_1, self.necklace_2, self.ring_1, self.ring_2
        ]

    def equip(self, equipment: Equipment) -> bool:
        """Trang bị một vật"""
        if equipment.equipment_type == EquipmentType.CORE:
            self.core = equipment
        elif equipment.equipment_type == EquipmentType.CHEST:
            self.chest = equipment
        elif equipment.equipment_type == EquipmentType.HELM:
            self.helm = equipment
        elif equipment.equipment_type == EquipmentType.GLOVES:
            self.gloves = equipment
        elif equipment.equipment_type == EquipmentType.BOOTS:
            self.boots = equipment
        elif equipment.equipment_type == EquipmentType.NECKLACE:
            if not self.necklace_1:
                self.necklace_1 = equipment
            elif not self.necklace_2:
                self.necklace_2 = equipment
            else:
                return False  # Đã trang bị 2 vòng cổ
        elif equipment.equipment_type == EquipmentType.RING:
            if not self.ring_1:
                self.ring_1 = equipment
            elif not self.ring_2:
                self.ring_2 = equipment
            else:
                return False  # Đã trang bị 2 nhẫn
        else:
            return False
        
        # Cập nhật effect stack bonus
        self._update_effect_stack_bonus()
        return True

    def _update_effect_stack_bonus(self):
        """Cập nhật các effect stack bonus từ trang sức"""
        self.effect_stack_bonus.clear()
        jewelry = [self.necklace_1, self.necklace_2, self.ring_1, self.ring_2]
        for equip in jewelry:
            if equip:
                for bonus in equip.bonuses:
                    if bonus.bonus_type == BonusType.EFFECT_STACK and bonus.effect_name:
                        # Max +1 per effect (ngay cả nếu nhiều trang sức)
                        self.effect_stack_bonus[bonus.effect_name] = 1

    def apply_set_to_character(self, character) -> Dict:
        """Áp dụng cả bộ trang bị vào nhân vật"""
        report = {"equipped": [], "effect_stack_bonus": self.effect_stack_bonus}
        for equip in self.get_all_equipment():
            if equip:
                result = equip.apply_to_character(character)
                if "error" not in result:
                    report["equipped"].append(result)
        return report

    def get_set_info(self) -> str:
        """Lấy thông tin bộ trang bị"""
        info = "\n╔═══════════════════════════════╗\n"
        info += "║    THÔNG TIN BỘ TRANG BỊ    ║\n"
        info += "╚═══════════════════════════════╝\n\n"

        slots = [
            ("Core", self.core),
            ("Chest", self.chest),
            ("Helm", self.helm),
            ("Gloves", self.gloves),
            ("Boots", self.boots),
            ("Necklace 1", self.necklace_1),
            ("Necklace 2", self.necklace_2),
            ("Ring 1", self.ring_1),
            ("Ring 2", self.ring_2),
        ]

        for slot_name, equip in slots:
            if equip:
                info += f"🎯 {slot_name}: {equip.name} ({equip.rarity.value})\n"
            else:
                info += f"🎯 {slot_name}: (trống)\n"

        if self.effect_stack_bonus:
            info += "\n⚡ Effect Stack Bonus:\n"
            for eff, bonus in self.effect_stack_bonus.items():
                info += f"  • +{bonus} stack {eff}\n"

        return info

    def __str__(self) -> str:
        return self.get_set_info()


# ---------------------------------------------------------------------------
# Example
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Tạo một chút trang bị random
    rng = random.Random(42)

    print("=== Tạo trang bị từ từng phẩm chất ===\n")

    for rarity in [Rarity.COMMON, Rarity.UNCOMMON, Rarity.RARE, Rarity.EPIC]:
        chest = Equipment(
            equipment_type=EquipmentType.CHEST,
            rarity=rarity,
            rng=rng
        )
        chest.generate_bonuses()
        print(chest)
        print()

    # Tạo một bộ trang bị hoàn chỉnh
    print("\n=== Bộ trang bị hoàn chỉnh (Rare) ===\n")

    equipment_set = EquipmentSet()

    for eq_type in [EquipmentType.CORE, EquipmentType.CHEST, EquipmentType.HELM, 
                    EquipmentType.GLOVES, EquipmentType.BOOTS]:
        eq = Equipment(
            equipment_type=eq_type,
            rarity=Rarity.RARE,
            rng=rng
        )
        eq.generate_bonuses()
        equipment_set.equip(eq)

    # Thêm vòng cổ và nhẫn
    necklace1 = Equipment(equipment_type=EquipmentType.NECKLACE, rarity=Rarity.UNCOMMON, rng=rng)
    necklace1.generate_bonuses()
    equipment_set.equip(necklace1)

    ring1 = Equipment(equipment_type=EquipmentType.RING, rarity=Rarity.UNCOMMON, rng=rng)
    ring1.generate_bonuses()
    equipment_set.equip(ring1)

    print(equipment_set)
