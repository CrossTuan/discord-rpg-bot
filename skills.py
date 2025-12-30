from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable
from enum import Enum
from classes import CharacterClass


class SkillType(Enum):
    """Loại skill"""
    ACTIVE = "Chủ động"
    PASSIVE = "Bị động"


class SkillTarget(Enum):
    """Mục tiêu skill"""
    SINGLE_ENEMY = "Một kẻ địch"
    ALL_ENEMIES = "Tất cả kẻ địch"
    SINGLE_ALLY = "Một đồng đội"
    ALL_ALLIES = "Tất cả đồng đội"
    SELF = "Bản thân"
    AOE_SWEEP = "Quét (1 chính + 2 phụ)"


@dataclass
class SkillEffect:
    """Hiệu ứng của skill"""
    damage_multiplier: float = 0.0  # % sát thương (0.7 = 70%)
    hits: int = 1  # Số đòn đánh
    status_effect: Optional[str] = None  # fire, poison, frost, stun, etc.
    status_chance: float = 1.0  # Tỷ lệ gây status effect
    heal_percent: float = 0.0  # % hồi máu
    mana_restore_percent: float = 0.0  # % hồi mana
    buff_stats: Dict[str, float] = field(default_factory=dict)  # Buff tăng stats
    buff_duration: int = 0  # Số turn buff tồn tại
    debuff_stats: Dict[str, float] = field(default_factory=dict)  # Debuff giảm stats
    debuff_duration: int = 0  # Số turn debuff tồn tại
    shield_percent: float = 0.0  # % tạo khiên (temporary shield)
    evasion_chance: float = 0.0  # % né tránh
    evasion_duration: int = 0  # Số turn né tránh
    guaranteed_dodge: int = 0  # Số đòn chắc chắn né
    damage_reduction: float = 0.0  # % giảm sát thương nhận vào
    counter_damage: float = 0.0  # % phản sát thương
    crit_guaranteed: bool = False  # Chắc chắn chí mạng
    
    # Special effects
    focus_stack: bool = False  # Tạo focus stack (x2 damage next turn)
    taunt: bool = False  # Khiêu khích
    taunt_duration: int = 0
    immunity: bool = False  # Miễn nhiễm sát thương
    immunity_duration: int = 0
    cleanse: bool = False  # Thanh tẩy debuff
    
    # AOE effects
    aoe_main_multiplier: float = 1.0  # Multiplier cho main target
    aoe_side_multiplier: float = 0.6  # Multiplier cho side targets


@dataclass
class Skill:
    """Kỹ năng"""
    skill_id: str
    name: str
    skill_type: SkillType
    mana_cost: int  # Nếu là % thì lưu âm (vd: -25 = 25% max mana)
    mana_cost_is_percent: bool = False
    target_type: SkillTarget = SkillTarget.SINGLE_ENEMY
    description: str = ""
    effects: SkillEffect = field(default_factory=SkillEffect)
    required_class: CharacterClass = CharacterClass.UNEMPLOYED
    cost_gold: int = 0
    cost_magic_stone: int = 0
    max_stacks: int = 1  # Max số lần stack (cho stance skills)
    
    def get_mana_cost(self, max_mana: int) -> int:
        """Tính mana cost thực tế"""
        if self.mana_cost_is_percent:
            return int(max_mana * abs(self.mana_cost) / 100)
        return self.mana_cost


# ==================== SKILL DEFINITIONS ====================

# ===== JOBLESS SKILLS =====
SKILL_STANCE_ATTACK = Skill(
    skill_id="stance_attack",
    name="Stance: Attack",
    skill_type=SkillType.ACTIVE,
    mana_cost=50,
    target_type=SkillTarget.SELF,
    description="Vào tư thế sẵn sàng tấn công, tăng 50% tấn công vật lý cơ bản, tối đa tăng 6 lần",
    effects=SkillEffect(
        buff_stats={"physical_attack": 0.5},
        buff_duration=999  # Permanent until combat ends
    ),
    required_class=CharacterClass.UNEMPLOYED,
    cost_gold=0,
    cost_magic_stone=0,
    max_stacks=6
)

SKILL_STANCE_DEFEND = Skill(
    skill_id="stance_defend",
    name="Stance: Defend",
    skill_type=SkillType.ACTIVE,
    mana_cost=50,
    target_type=SkillTarget.SELF,
    description="Vào tư thế sẵn sàng phòng thủ, tăng 50% phòng thủ cơ bản, tối đa tăng 6 lần",
    effects=SkillEffect(
        buff_stats={"defense": 0.5},
        buff_duration=999
    ),
    required_class=CharacterClass.UNEMPLOYED,
    cost_gold=100,
    cost_magic_stone=10,
    max_stacks=6
)

SKILL_STANCE_PARRY = Skill(
    skill_id="stance_parry",
    name="Stance: Parry",
    skill_type=SkillType.ACTIVE,
    mana_cost=70,
    target_type=SkillTarget.SELF,
    description="Vào tư thế sẵn sàng phản đòn, giảm 50% sát thương nhận vào và phản 40% sát thương",
    effects=SkillEffect(
        damage_reduction=0.5,
        counter_damage=0.4,
        buff_duration=1  # Chỉ 1 turn
    ),
    required_class=CharacterClass.UNEMPLOYED,
    cost_gold=150,
    cost_magic_stone=15,
    max_stacks=1
)

# ===== TRAINEE WARRIOR SKILLS =====
SKILL_STRIKES = Skill(
    skill_id="strikes",
    name="Strikes",
    skill_type=SkillType.ACTIVE,
    mana_cost=10,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Đòn đánh được tru rèn với lượng sát thương bằng 70%",
    effects=SkillEffect(damage_multiplier=0.7, hits=1),
    required_class=CharacterClass.TRAINEE_WARRIOR,
    cost_gold=200,
    cost_magic_stone=20
)

SKILL_DOUBLE_STRIKES = Skill(
    skill_id="double_strikes",
    name="Double Strikes",
    skill_type=SkillType.ACTIVE,
    mana_cost=20,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="2 đòn đánh liên tiếp với lượng sát thương mỗi đòn là 45%",
    effects=SkillEffect(damage_multiplier=0.45, hits=2),
    required_class=CharacterClass.TRAINEE_WARRIOR,
    cost_gold=300,
    cost_magic_stone=30
)

SKILL_FOCUS = Skill(
    skill_id="focus",
    name="Focus",
    skill_type=SkillType.ACTIVE,
    mana_cost=30,
    target_type=SkillTarget.SELF,
    description="Tập trung trong 1 lượt và nhân 2 lượng sát thương ở đòn đánh tiếp theo",
    effects=SkillEffect(focus_stack=True),
    required_class=CharacterClass.TRAINEE_WARRIOR,
    cost_gold=400,
    cost_magic_stone=40,
    max_stacks=1
)

SKILL_TAUNT = Skill(
    skill_id="taunt",
    name="Taunt",
    skill_type=SkillType.ACTIVE,
    mana_cost=30,
    target_type=SkillTarget.ALL_ENEMIES,
    description="Khiêu khích kẻ địch khiến mọi kẻ địch giảm 20% tấn công và bị hiệu ứng khiêu khích",
    effects=SkillEffect(
        debuff_stats={"attack": -0.2},
        debuff_duration=3,
        taunt=True,
        taunt_duration=3
    ),
    required_class=CharacterClass.TRAINEE_WARRIOR,
    cost_gold=500,
    cost_magic_stone=50
)

# ===== TRAINEE THIEF SKILLS =====
SKILL_SHIV = Skill(
    skill_id="shiv",
    name="Shiv",
    skill_type=SkillType.ACTIVE,
    mana_cost=10,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Sử dụng dao găm đâm thẳng vào đối phương với lượng sát thương bằng 70%",
    effects=SkillEffect(damage_multiplier=0.7, hits=1),
    required_class=CharacterClass.TRAINEE_THIEF,
    cost_gold=200,
    cost_magic_stone=20
)

SKILL_CRITICAL_STRIKES = Skill(
    skill_id="critical_strikes",
    name="Critical Strikes",
    skill_type=SkillType.ACTIVE,
    mana_cost=20,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Đâm thẳng vào điểm yếu với 70% sát thương, đòn này chắc chắn chí mạng",
    effects=SkillEffect(damage_multiplier=0.7, hits=1, crit_guaranteed=True),
    required_class=CharacterClass.TRAINEE_THIEF,
    cost_gold=300,
    cost_magic_stone=30
)

SKILL_EVASION = Skill(
    skill_id="evasion",
    name="Evasion",
    skill_type=SkillType.ACTIVE,
    mana_cost=30,
    target_type=SkillTarget.SELF,
    description="Buff né tránh giúp nhân vật có 40% né tránh trong 3 lượt",
    effects=SkillEffect(evasion_chance=0.4, evasion_duration=3),
    required_class=CharacterClass.TRAINEE_THIEF,
    cost_gold=400,
    cost_magic_stone=40
)

SKILL_POISONED_SHIV = Skill(
    skill_id="poisoned_shiv",
    name="Poisoned Shiv",
    skill_type=SkillType.ACTIVE,
    mana_cost=10,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Ném dao găm tẩm độc với 60% sát thương, chắc chắn gây poison",
    effects=SkillEffect(
        damage_multiplier=0.6,
        hits=1,
        status_effect="poison",
        status_chance=1.0
    ),
    required_class=CharacterClass.TRAINEE_THIEF,
    cost_gold=500,
    cost_magic_stone=50
)

# ===== TRAINEE MAGE SKILLS =====
SKILL_ENERGY_BALL = Skill(
    skill_id="energy_ball",
    name="Energy Ball",
    skill_type=SkillType.ACTIVE,
    mana_cost=10,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Tạo quả cầu năng lượng cơ bản với 70% sát thương",
    effects=SkillEffect(damage_multiplier=0.7, hits=1),
    required_class=CharacterClass.TRAINEE_MAGE,
    cost_gold=200,
    cost_magic_stone=20
)

SKILL_FIRE_BALL = Skill(
    skill_id="fire_ball",
    name="Fire Ball",
    skill_type=SkillType.ACTIVE,
    mana_cost=25,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Tạo quả cầu lửa với 100% sát thương, chắc chắn gây fire",
    effects=SkillEffect(
        damage_multiplier=1.0,
        hits=1,
        status_effect="fire",
        status_chance=1.0
    ),
    required_class=CharacterClass.TRAINEE_MAGE,
    cost_gold=300,
    cost_magic_stone=30
)

SKILL_MEDITATION = Skill(
    skill_id="meditation",
    name="Meditation",
    skill_type=SkillType.ACTIVE,
    mana_cost=0,
    target_type=SkillTarget.SELF,
    description="Thiền để hồi 40% mana",
    effects=SkillEffect(mana_restore_percent=0.4),
    required_class=CharacterClass.TRAINEE_MAGE,
    cost_gold=400,
    cost_magic_stone=40
)

SKILL_MAGIC_SHIELD = Skill(
    skill_id="magic_shield",
    name="Magic Shield",
    skill_type=SkillType.ACTIVE,
    mana_cost=25,
    mana_cost_is_percent=True,
    target_type=SkillTarget.SELF,
    description="Tạo khiên tạm thời bằng 25% mana tối đa",
    effects=SkillEffect(shield_percent=0.25),
    required_class=CharacterClass.TRAINEE_MAGE,
    cost_gold=500,
    cost_magic_stone=50
)

# ===== TRAINEE CLERIC SKILLS =====
SKILL_HOLY_SHOCK = Skill(
    skill_id="holy_shock",
    name="Holy Shock",
    skill_type=SkillType.ACTIVE,
    mana_cost=15,
    target_type=SkillTarget.ALL_ENEMIES,
    description="Luồng điện đánh tất cả kẻ địch với 45% sát thương",
    effects=SkillEffect(damage_multiplier=0.45, hits=1),
    required_class=CharacterClass.TRAINEE_CLERIC,
    cost_gold=200,
    cost_magic_stone=20
)

SKILL_HOLY_FIST = Skill(
    skill_id="holy_fist",
    name="Holy Fist",
    skill_type=SkillType.ACTIVE,
    mana_cost=25,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Nắm đấm thần thánh với 100% sát thương",
    effects=SkillEffect(damage_multiplier=1.0, hits=1),
    required_class=CharacterClass.TRAINEE_CLERIC,
    cost_gold=300,
    cost_magic_stone=30
)

SKILL_HEALING = Skill(
    skill_id="healing",
    name="Healing",
    skill_type=SkillType.ACTIVE,
    mana_cost=30,
    target_type=SkillTarget.SINGLE_ALLY,
    description="Hồi phục 30% máu tối đa cho bản thân hoặc đồng đội",
    effects=SkillEffect(heal_percent=0.3),
    required_class=CharacterClass.TRAINEE_CLERIC,
    cost_gold=400,
    cost_magic_stone=40
)

SKILL_PRAY = Skill(
    skill_id="pray",
    name="Pray",
    skill_type=SkillType.ACTIVE,
    mana_cost=0,
    target_type=SkillTarget.SELF,
    description="Cầu nguyện để hồi 10% HP và 15% MP",
    effects=SkillEffect(heal_percent=0.1, mana_restore_percent=0.15),
    required_class=CharacterClass.TRAINEE_CLERIC,
    cost_gold=500,
    cost_magic_stone=50
)

# ===== NOVICE WARRIOR SKILLS =====
SKILL_SWEEP_KICK = Skill(
    skill_id="sweep_kick",
    name="Sweep Kick",
    skill_type=SkillType.ACTIVE,
    mana_cost=50,
    target_type=SkillTarget.AOE_SWEEP,
    description="Đòn đá quét: main target 100%, side targets 60%",
    effects=SkillEffect(
        damage_multiplier=1.0,
        hits=1,
        aoe_main_multiplier=1.0,
        aoe_side_multiplier=0.6
    ),
    required_class=CharacterClass.NOVICE_WARRIOR,
    cost_gold=1000,
    cost_magic_stone=100
)

SKILL_BASHING_STRIKES = Skill(
    skill_id="bashing_strikes",
    name="Bashing Strikes",
    skill_type=SkillType.ACTIVE,
    mana_cost=35,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Đòn chấn động 90% sát thương, 50% gây stun",
    effects=SkillEffect(
        damage_multiplier=0.9,
        hits=1,
        status_effect="stun",
        status_chance=0.5
    ),
    required_class=CharacterClass.NOVICE_WARRIOR,
    cost_gold=1200,
    cost_magic_stone=120
)

SKILL_FURY_ROAR = Skill(
    skill_id="fury_roar",
    name="Fury Roar",
    skill_type=SkillType.ACTIVE,
    mana_cost=50,
    target_type=SkillTarget.ALL_ENEMIES,
    description="Gầm hung tơn làm giảm 30% tấn công của tất cả kẻ địch (max stack: 6)",
    effects=SkillEffect(
        debuff_stats={"attack": -0.3},
        debuff_duration=999
    ),
    required_class=CharacterClass.NOVICE_WARRIOR,
    cost_gold=1500,
    cost_magic_stone=150,
    max_stacks=6
)

SKILL_PAIN_AND_GAIN = Skill(
    skill_id="pain_and_gain",
    name="Pain and Gain",
    skill_type=SkillType.ACTIVE,
    mana_cost=45,
    target_type=SkillTarget.SELF,
    description="Khi bị tấn công sẽ hồi 4% máu tối đa, duy trì 5 lượt",
    effects=SkillEffect(
        buff_stats={"heal_on_hit": 0.04},
        buff_duration=5
    ),
    required_class=CharacterClass.NOVICE_WARRIOR,
    cost_gold=1800,
    cost_magic_stone=180,
    max_stacks=1
)

# ===== NOVICE THIEF SKILLS =====
SKILL_IMPROVED_SHIV = Skill(
    skill_id="improved_shiv",
    name="Improved Shiv",
    skill_type=SkillType.ACTIVE,
    mana_cost=30,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Dao găm cải tiến với 110% sát thương",
    effects=SkillEffect(damage_multiplier=1.1, hits=1),
    required_class=CharacterClass.NOVICE_THIEF,
    cost_gold=1000,
    cost_magic_stone=100
)

SKILL_RAPID_THRUST = Skill(
    skill_id="rapid_thrust",
    name="Rapid Thrust",
    skill_type=SkillType.ACTIVE,
    mana_cost=45,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Đâm 3 lần với 60% sát thương mỗi đòn",
    effects=SkillEffect(damage_multiplier=0.6, hits=3),
    required_class=CharacterClass.NOVICE_THIEF,
    cost_gold=1200,
    cost_magic_stone=120
)

SKILL_INSTINCT = Skill(
    skill_id="instinct",
    name="Instinct",
    skill_type=SkillType.ACTIVE,
    mana_cost=50,
    target_type=SkillTarget.SELF,
    description="Chắc chắn né 2 đòn đánh",
    effects=SkillEffect(guaranteed_dodge=2),
    required_class=CharacterClass.NOVICE_THIEF,
    cost_gold=1500,
    cost_magic_stone=150
)

SKILL_CHEAT_DEATH = Skill(
    skill_id="cheat_death",
    name="Cheat Death",
    skill_type=SkillType.PASSIVE,
    mana_cost=0,
    target_type=SkillTarget.SELF,
    description="Khi máu về 0, hồi 8% máu thay vì chết (1 lần duy nhất)",
    effects=SkillEffect(heal_percent=0.08),
    required_class=CharacterClass.NOVICE_THIEF,
    cost_gold=2000,
    cost_magic_stone=200
)

# ===== NOVICE MAGE SKILLS =====
SKILL_FIRE_ARROWS = Skill(
    skill_id="fire_arrows",
    name="Fire Arrows",
    skill_type=SkillType.ACTIVE,
    mana_cost=75,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="3 mũi tên lửa, mỗi đòn 90% sát thương, 75% gây fire",
    effects=SkillEffect(
        damage_multiplier=0.9,
        hits=3,
        status_effect="fire",
        status_chance=0.75
    ),
    required_class=CharacterClass.NOVICE_MAGE,
    cost_gold=1000,
    cost_magic_stone=100
)

SKILL_ICE_SHATTERING = Skill(
    skill_id="ice_shattering",
    name="Ice Shattering",
    skill_type=SkillType.ACTIVE,
    mana_cost=75,
    target_type=SkillTarget.ALL_ENEMIES,
    description="Bomb băng nổ tấn công tất cả địch, 50% gây frost",
    effects=SkillEffect(
        damage_multiplier=0.6,
        hits=1,
        status_effect="frost",
        status_chance=0.5
    ),
    required_class=CharacterClass.NOVICE_MAGE,
    cost_gold=1200,
    cost_magic_stone=120
)

SKILL_SPIKED_WALL = Skill(
    skill_id="spiked_wall",
    name="Spiked Wall",
    skill_type=SkillType.ACTIVE,
    mana_cost=60,
    target_type=SkillTarget.SELF,
    description="Tường đất gai, miễn nhiễm sát thương trong 2 lượt",
    effects=SkillEffect(immunity=True, immunity_duration=2),
    required_class=CharacterClass.NOVICE_MAGE,
    cost_gold=1500,
    cost_magic_stone=150
)

SKILL_INNATE_MAGIC = Skill(
    skill_id="innate_magic",
    name="Innate Magic",
    skill_type=SkillType.PASSIVE,
    mana_cost=0,
    target_type=SkillTarget.SELF,
    description="Mỗi lượt hồi phục 5% mana",
    effects=SkillEffect(mana_restore_percent=0.05),
    required_class=CharacterClass.NOVICE_MAGE,
    cost_gold=1800,
    cost_magic_stone=180
)

# ===== NOVICE CLERIC SKILLS =====
SKILL_AURA = Skill(
    skill_id="aura",
    name="Aura",
    skill_type=SkillType.ACTIVE,
    mana_cost=10,
    mana_cost_is_percent=True,
    target_type=SkillTarget.SELF,
    description="Hào quang tăng sát thương tương đương 10% mana tiêu thụ",
    effects=SkillEffect(
        buff_stats={"aura_damage": 0.1},
        buff_duration=3
    ),
    required_class=CharacterClass.NOVICE_CLERIC,
    cost_gold=1000,
    cost_magic_stone=100
)

SKILL_DIVINE_SWORD = Skill(
    skill_id="divine_sword",
    name="Divine Sword",
    skill_type=SkillType.ACTIVE,
    mana_cost=75,
    target_type=SkillTarget.SINGLE_ENEMY,
    description="Thanh kiếm thần thánh với 150% sát thương",
    effects=SkillEffect(damage_multiplier=1.5, hits=1),
    required_class=CharacterClass.NOVICE_CLERIC,
    cost_gold=1200,
    cost_magic_stone=120
)

SKILL_HEALING_LIGHT = Skill(
    skill_id="healing_light",
    name="Healing Light",
    skill_type=SkillType.ACTIVE,
    mana_cost=100,
    target_type=SkillTarget.ALL_ALLIES,
    description="Hồi phục 30% máu cho toàn bộ tổ đội",
    effects=SkillEffect(heal_percent=0.3),
    required_class=CharacterClass.NOVICE_CLERIC,
    cost_gold=1500,
    cost_magic_stone=150
)

SKILL_PURIFICATION = Skill(
    skill_id="purification",
    name="Purification",
    skill_type=SkillType.ACTIVE,
    mana_cost=60,
    target_type=SkillTarget.SINGLE_ALLY,
    description="Thanh tẩy hoàn toàn các debuff và status effects",
    effects=SkillEffect(cleanse=True),
    required_class=CharacterClass.NOVICE_CLERIC,
    cost_gold=1800,
    cost_magic_stone=180
)


# ==================== SKILL REGISTRY ====================

ALL_SKILLS: Dict[str, Skill] = {
    # Jobless
    "stance_attack": SKILL_STANCE_ATTACK,
    "stance_defend": SKILL_STANCE_DEFEND,
    "stance_parry": SKILL_STANCE_PARRY,
    
    # Trainee Warrior
    "strikes": SKILL_STRIKES,
    "double_strikes": SKILL_DOUBLE_STRIKES,
    "focus": SKILL_FOCUS,
    "taunt": SKILL_TAUNT,
    
    # Trainee Thief
    "shiv": SKILL_SHIV,
    "critical_strikes": SKILL_CRITICAL_STRIKES,
    "evasion": SKILL_EVASION,
    "poisoned_shiv": SKILL_POISONED_SHIV,
    
    # Trainee Mage
    "energy_ball": SKILL_ENERGY_BALL,
    "fire_ball": SKILL_FIRE_BALL,
    "meditation": SKILL_MEDITATION,
    "magic_shield": SKILL_MAGIC_SHIELD,
    
    # Trainee Cleric
    "holy_shock": SKILL_HOLY_SHOCK,
    "holy_fist": SKILL_HOLY_FIST,
    "healing": SKILL_HEALING,
    "pray": SKILL_PRAY,
    
    # Novice Warrior
    "sweep_kick": SKILL_SWEEP_KICK,
    "bashing_strikes": SKILL_BASHING_STRIKES,
    "fury_roar": SKILL_FURY_ROAR,
    "pain_and_gain": SKILL_PAIN_AND_GAIN,
    
    # Novice Thief
    "improved_shiv": SKILL_IMPROVED_SHIV,
    "rapid_thrust": SKILL_RAPID_THRUST,
    "instinct": SKILL_INSTINCT,
    "cheat_death": SKILL_CHEAT_DEATH,
    
    # Novice Mage
    "fire_arrows": SKILL_FIRE_ARROWS,
    "ice_shattering": SKILL_ICE_SHATTERING,
    "spiked_wall": SKILL_SPIKED_WALL,
    "innate_magic": SKILL_INNATE_MAGIC,
    
    # Novice Cleric
    "aura": SKILL_AURA,
    "divine_sword": SKILL_DIVINE_SWORD,
    "healing_light": SKILL_HEALING_LIGHT,
    "purification": SKILL_PURIFICATION,
}


# Skills by class
SKILLS_BY_CLASS: Dict[CharacterClass, List[str]] = {
    CharacterClass.UNEMPLOYED: ["stance_attack", "stance_defend", "stance_parry"],
    
    CharacterClass.TRAINEE_WARRIOR: ["strikes", "double_strikes", "focus", "taunt"],
    CharacterClass.TRAINEE_THIEF: ["shiv", "critical_strikes", "evasion", "poisoned_shiv"],
    CharacterClass.TRAINEE_MAGE: ["energy_ball", "fire_ball", "meditation", "magic_shield"],
    CharacterClass.TRAINEE_CLERIC: ["holy_shock", "holy_fist", "healing", "pray"],
    
    CharacterClass.NOVICE_WARRIOR: ["sweep_kick", "bashing_strikes", "fury_roar", "pain_and_gain"],
    CharacterClass.NOVICE_THIEF: ["improved_shiv", "rapid_thrust", "instinct", "cheat_death"],
    CharacterClass.NOVICE_MAGE: ["fire_arrows", "ice_shattering", "spiked_wall", "innate_magic"],
    CharacterClass.NOVICE_CLERIC: ["aura", "divine_sword", "healing_light", "purification"],
}


# ==================== SKILL MANAGEMENT ====================

@dataclass
class SkillManager:
    """Quản lý skills của character"""
    unlocked_skills: List[str] = field(default_factory=list)  # Skills đã unlock
    equipped_skills: List[str] = field(default_factory=list)  # Skills đang trang bị
    
    def unlock_skill(self, skill_id: str, wallet) -> Dict:
        """
        Unlock skill mới
        
        Returns:
            Dict với keys: success, message
        """
        if skill_id not in ALL_SKILLS:
            return {"success": False, "message": "Skill không tồn tại"}
        
        skill = ALL_SKILLS[skill_id]
        
        if skill_id in self.unlocked_skills:
            return {"success": False, "message": f"{skill.name} đã được unlock rồi"}
        
        # Check cost
        if wallet.gold < skill.cost_gold:
            return {
                "success": False,
                "message": f"Không đủ gold! Cần {skill.cost_gold}, có {wallet.gold}"
            }
        
        if wallet.magic_stone < skill.cost_magic_stone:
            return {
                "success": False,
                "message": f"Không đủ magic stone! Cần {skill.cost_magic_stone}, có {wallet.magic_stone}"
            }
        
        # Pay cost
        wallet.spend_gold(skill.cost_gold)
        wallet.spend_magic_stone(skill.cost_magic_stone)
        
        # Unlock
        self.unlocked_skills.append(skill_id)
        self.equipped_skills.append(skill_id)  # Auto equip
        
        return {
            "success": True,
            "message": f"✨ Đã unlock {skill.name}! Chi phí: {skill.cost_gold} gold, {skill.cost_magic_stone} magic stone"
        }
    
    def equip_skill(self, skill_id: str) -> Dict:
        """Trang bị skill"""
        if skill_id not in self.unlocked_skills:
            return {"success": False, "message": "Skill chưa được unlock"}
        
        if skill_id in self.equipped_skills:
            return {"success": False, "message": "Skill đã được trang bị rồi"}
        
        self.equipped_skills.append(skill_id)
        return {"success": True, "message": f"✅ Đã trang bị {ALL_SKILLS[skill_id].name}"}
    
    def unequip_skill(self, skill_id: str) -> Dict:
        """Gỡ skill (để giảm lựa chọn)"""
        if skill_id not in self.equipped_skills:
            return {"success": False, "message": "Skill chưa được trang bị"}
        
        self.equipped_skills.remove(skill_id)
        return {"success": True, "message": f"❌ Đã gỡ {ALL_SKILLS[skill_id].name}"}
    
    def get_available_skills(self, current_class: CharacterClass) -> List[Skill]:
        """
        Lấy danh sách skills có thể dùng (based on current class)
        
        Khi đổi nghề, chỉ giữ skill từ jobless + các nghề đã học trước đó
        """
        available = []
        
        # Always have jobless skills if unlocked
        for skill_id in self.equipped_skills:
            skill = ALL_SKILLS.get(skill_id)
            if not skill:
                continue
            
            # Keep if jobless skill
            if skill.required_class == CharacterClass.UNEMPLOYED:
                available.append(skill)
            # Keep if same class or same class line
            elif self._is_skill_available_for_class(skill.required_class, current_class):
                available.append(skill)
        
        return available
    
    def _is_skill_available_for_class(self, skill_class: CharacterClass, current_class: CharacterClass) -> bool:
        """Check xem skill có available cho class hiện tại không"""
        # Same class
        if skill_class == current_class:
            return True
        
        # Check class progression line
        class_lines = {
            CharacterClass.NOVICE_WARRIOR: [CharacterClass.TRAINEE_WARRIOR],
            CharacterClass.NOVICE_THIEF: [CharacterClass.TRAINEE_THIEF],
            CharacterClass.NOVICE_MAGE: [CharacterClass.TRAINEE_MAGE],
            CharacterClass.NOVICE_CLERIC: [CharacterClass.TRAINEE_CLERIC],
        }
        
        # If current is novice, check if skill is from trainee of same line
        if current_class in class_lines:
            return skill_class in class_lines[current_class]
        
        return False
    
    def display_skills(self, current_class: CharacterClass) -> str:
        """Hiển thị skills"""
        lines = ["=" * 60, "🎯 SKILL MANAGER", "=" * 60]
        
        available = self.get_available_skills(current_class)
        
        lines.append(f"\n📚 Unlocked: {len(self.unlocked_skills)} skills")
        lines.append(f"⚔️ Equipped: {len(self.equipped_skills)} skills")
        lines.append(f"✨ Available (current class): {len(available)} skills")
        
        lines.append("\n【AVAILABLE SKILLS】")
        if not available:
            lines.append("  (Chưa có skill nào)")
        else:
            for skill in available:
                mana_str = f"{skill.mana_cost}%" if skill.mana_cost_is_percent else f"{skill.mana_cost}"
                lines.append(f"  • {skill.name} (Mana: {mana_str}) - {skill.skill_type.value}")
                lines.append(f"    {skill.description}")
        
        lines.append("=" * 60)
        return "\n".join(lines)
