"""
Enemy system for RPG Discord Bot
Hệ thống kẻ địch: bình thường, elite, boss
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
import random


class EnemyType(Enum):
    """Loại kẻ địch"""
    NORMAL = "normal"      # 100% stats, 90% spawn chance
    ELITE = "elite"        # 200% stats, +TS=100% HP, guaranteed status effect, 10% spawn chance
    BOSS = "boss"          # Custom stats, party scaling


class StatusEffect(Enum):
    """Hiệu ứng sát thương có thể gây ra"""
    SLASH = "slash"
    IMPACT = "impact"
    PIERCE = "pierce"
    FIRE = "fire"
    ICE = "ice"
    LIGHTNING = "lightning"
    POISON = "poison"
    BLEED = "bleed"


@dataclass
class AttackPattern:
    """Đòn đánh của kẻ địch"""
    name: str                           # Tên đòn đánh
    damage_multiplier: float            # % sát thương so với ATK (1.0 = 100%)
    status_chance: float = 0.0          # Xác suất gây status effect
    status_type: Optional[StatusEffect] = None  # Loại status effect
    hits_all: bool = False              # Đánh tất cả mục tiêu
    weight: int = 100                   # Trọng số để chọn đòn (%)
    special_text: Optional[str] = None  # Text đặc biệt (như "NÓ ĐANG HÚ LÊN...")
    is_charging: bool = False           # Đòn đánh 2 turn (turn 1 charge, turn 2 attack)
    debuff_type: Optional[str] = None   # Loại debuff (atk_down, def_down, etc)
    debuff_value: float = 0.0           # Giá trị debuff
    debuff_duration: int = 0            # Thời gian duy trì (turns)
    debuff_max_stacks: int = 1          # Số stack tối đa


@dataclass
class LootItem:
    """Item rơi ra khi đánh bại"""
    item_name: str                      # Tên item
    chance: float                       # Xác suất rơi (0.0-1.0)
    quantity: int = 1                   # Số lượng
    quantity_range: Optional[Tuple[int, int]] = None  # Range ngẫu nhiên (min, max)


@dataclass
class LootTable:
    """Bảng loot của kẻ địch"""
    exp: int                            # EXP nhận được
    gold: int                           # Gold nhận được
    items: List[LootItem] = field(default_factory=list)  # Các item có thể rơi


@dataclass
class EnemyStats:
    """Chỉ số của kẻ địch"""
    hp: int
    ts: int = 0                         # Temporary Shield
    defense: int = 0
    resistance: int = 0
    attack: int = 0
    slash: int = 0                      # Phân bổ sát thương
    impact: int = 0
    pierce: int = 0
    crit_chance: float = 0.05           # 5% mặc định
    crit_damage: float = 1.5            # 150% mặc định
    status_chance: float = 0.0          # Xác suất gây status


@dataclass
class EnemyDefinition:
    """Định nghĩa kẻ địch"""
    name: str                           # Tên cơ bản (boar, wolf, etc)
    display_name: str                   # Tên hiển thị
    level: int
    stats: EnemyStats
    attacks: List[AttackPattern]
    loot: LootTable
    passive: Optional[str] = None       # Kỹ năng bị động
    area: str = "area_1"                # Khu vực xuất hiện


@dataclass
class Enemy:
    """Instance của kẻ địch trong trận đánh"""
    definition: EnemyDefinition
    enemy_type: EnemyType
    current_hp: int = 0
    current_ts: int = 0
    elite_prefix: Optional[str] = None  # Fire, Impact, Slash, etc cho elite
    is_charging: bool = False           # Đang charge đòn đánh đặc biệt
    charged_attack: Optional[AttackPattern] = None
    debuffs: Dict[str, Dict] = field(default_factory=dict)  # {debuff_name: {value, duration, stacks}}
    
    def __post_init__(self):
        if self.current_hp == 0:
            self.current_hp = self.definition.stats.hp
        if self.current_ts == 0:
            self.current_ts = self.definition.stats.ts
    
    def is_alive(self) -> bool:
        """Kiểm tra còn sống"""
        return self.current_hp > 0
    
    def get_display_name(self) -> str:
        """Lấy tên hiển thị đầy đủ"""
        if self.enemy_type == EnemyType.ELITE and self.elite_prefix:
            return f"{self.elite_prefix} {self.definition.display_name} (Elite) Lv{self.definition.level}"
        elif self.enemy_type == EnemyType.BOSS:
            return f"[BOSS] {self.definition.display_name}"
        else:
            return f"{self.definition.display_name} Lv{self.definition.level}"
    
    def choose_attack(self) -> AttackPattern:
        """Chọn đòn đánh ngẫu nhiên theo trọng số"""
        # Nếu đang charge, thực hiện đòn đã charge
        if self.is_charging and self.charged_attack:
            self.is_charging = False
            attack = self.charged_attack
            self.charged_attack = None
            return attack
        
        total_weight = sum(a.weight for a in self.definition.attacks)
        rand = random.randint(1, total_weight)
        
        cumulative = 0
        for attack in self.definition.attacks:
            cumulative += attack.weight
            if rand <= cumulative:
                # Nếu là đòn charging, set flag
                if attack.is_charging:
                    self.is_charging = True
                    self.charged_attack = attack
                return attack
        
        return self.definition.attacks[0]


# ============================================================================
# AREA 1 - ENEMY DEFINITIONS
# ============================================================================

def create_boar(level: int) -> EnemyDefinition:
    """Tạo Boar với level cụ thể"""
    boar_stats = {
        1: EnemyStats(hp=28, defense=4, resistance=2, attack=5, slash=1, impact=3, pierce=1, crit_chance=0.05),
        2: EnemyStats(hp=40, defense=6, resistance=4, attack=8, slash=2, impact=4, pierce=2, crit_chance=0.05),
        3: EnemyStats(hp=52, defense=10, resistance=6, attack=12, slash=3, impact=6, pierce=3, crit_chance=0.05),
    }
    
    loot_normal = {
        1: LootTable(exp=20, gold=25, items=[
            LootItem("meat", 0.70),
            LootItem("light_leather", 0.10),
            LootItem("random_equipment_common_rare_lv1_3", 0.20),
        ]),
        2: LootTable(exp=25, gold=35, items=[
            LootItem("meat", 0.70),
            LootItem("light_leather", 0.10),
            LootItem("random_equipment_common_rare_lv1_3", 0.20),
        ]),
        3: LootTable(exp=30, gold=45, items=[
            LootItem("meat", 0.70),
            LootItem("light_leather", 0.10),
            LootItem("random_equipment_common_rare_lv1_3", 0.20),
        ]),
    }
    
    attacks = [
        AttackPattern(name="Húc", damage_multiplier=1.0, weight=100)
    ]
    
    return EnemyDefinition(
        name="boar",
        display_name="Boar",
        level=level,
        stats=boar_stats[level],
        attacks=attacks,
        loot=loot_normal[level],
        area="area_1"
    )


def create_cave_bat(level: int) -> EnemyDefinition:
    """Tạo Cave Bat với level cụ thể"""
    bat_stats = {
        2: EnemyStats(hp=25, defense=4, resistance=3, attack=9, slash=4, impact=1, pierce=4, crit_chance=0.08),
        3: EnemyStats(hp=38, defense=6, resistance=5, attack=14, slash=6, impact=2, pierce=6, crit_chance=0.08),
        4: EnemyStats(hp=50, defense=8, resistance=7, attack=19, slash=8, impact=3, pierce=8, crit_chance=0.08),
    }
    
    loot_normal = {
        2: LootTable(exp=22, gold=28, items=[
            LootItem("low_grade_meat", 0.70),
            LootItem("light_hide", 0.10),
            LootItem("random_equipment_common_rare_lv2_4", 0.20),
        ]),
        3: LootTable(exp=28, gold=36, items=[
            LootItem("low_grade_meat", 0.70),
            LootItem("light_hide", 0.10),
            LootItem("random_equipment_common_rare_lv2_4", 0.20),
        ]),
        4: LootTable(exp=34, gold=44, items=[
            LootItem("low_grade_meat", 0.70),
            LootItem("light_hide", 0.10),
            LootItem("random_equipment_common_rare_lv2_4", 0.20),
        ]),
    }
    
    attacks = [
        AttackPattern(name="Cắn", damage_multiplier=1.0, status_chance=0.20, status_type=StatusEffect.POISON, weight=100)
    ]
    
    return EnemyDefinition(
        name="cave_bat",
        display_name="Cave Bat",
        level=level,
        stats=bat_stats[level],
        attacks=attacks,
        loot=loot_normal[level],
        area="area_1"
    )


def create_slime(level: int) -> EnemyDefinition:
    """Tạo Slime với level cụ thể"""
    slime_stats = {
        4: EnemyStats(hp=32, ts=16, defense=10, resistance=100, attack=8, slash=2, impact=4, pierce=2, crit_chance=0.05),
        5: EnemyStats(hp=40, ts=20, defense=15, resistance=110, attack=10, slash=3, impact=4, pierce=3, crit_chance=0.05),
        6: EnemyStats(hp=48, ts=24, defense=18, resistance=120, attack=12, slash=3, impact=6, pierce=3, crit_chance=0.05),
    }
    
    loot_normal = {
        4: LootTable(exp=38, gold=40, items=[
            LootItem("monster_meat", 0.70),
            LootItem("random_equipment_common_rare_lv4_6", 0.30),
        ]),
        5: LootTable(exp=50, gold=55, items=[
            LootItem("monster_meat", 0.70),
            LootItem("random_equipment_common_rare_lv4_6", 0.30),
        ]),
        6: LootTable(exp=62, gold=70, items=[
            LootItem("monster_meat", 0.70),
            LootItem("random_equipment_common_rare_lv4_6", 0.30),
        ]),
    }
    
    attacks = [
        AttackPattern(name="Húc", damage_multiplier=1.0, weight=100)
    ]
    
    return EnemyDefinition(
        name="slime",
        display_name="Slime",
        level=level,
        stats=slime_stats[level],
        attacks=attacks,
        loot=loot_normal[level],
        passive="reduce_60_if_no_status_damage",  # Giảm 60% sát thương nếu không có status damage
        area="area_1"
    )


def create_wolf(level: int) -> EnemyDefinition:
    """Tạo Wolf với level cụ thể"""
    wolf_stats = {
        5: EnemyStats(hp=70, defense=10, resistance=20, attack=14, slash=10, impact=2, pierce=2, crit_chance=0.15, status_chance=0.20),
        6: EnemyStats(hp=82, defense=12, resistance=25, attack=20, slash=16, impact=2, pierce=2, crit_chance=0.15, status_chance=0.20),
        7: EnemyStats(hp=95, defense=10, resistance=20, attack=26, slash=20, impact=3, pierce=3, crit_chance=0.15, status_chance=0.20),
    }
    
    loot_normal = {
        5: LootTable(exp=55, gold=60, items=[
            LootItem("meat", 0.50),
            LootItem("light_hide", 0.30),
            LootItem("random_equipment_common_rare_lv5_7", 0.20),
        ]),
        6: LootTable(exp=70, gold=75, items=[
            LootItem("meat", 0.50),
            LootItem("light_hide", 0.30),
            LootItem("random_equipment_common_rare_lv5_7", 0.20),
        ]),
        7: LootTable(exp=85, gold=90, items=[
            LootItem("meat", 0.50),
            LootItem("light_hide", 0.30),
            LootItem("random_equipment_common_rare_lv5_7", 0.20),
        ]),
    }
    
    attacks = [
        AttackPattern(name="Cắn", damage_multiplier=1.0, weight=50),
        AttackPattern(name="Cào", damage_multiplier=0.8, status_chance=0.50, status_type=StatusEffect.SLASH, weight=50),
    ]
    
    return EnemyDefinition(
        name="wolf",
        display_name="Wolf",
        level=level,
        stats=wolf_stats[level],
        attacks=attacks,
        loot=loot_normal[level],
        area="area_1"
    )


def create_alpha_great_wolf(party_size: int = 1) -> EnemyDefinition:
    """Tạo Alpha Great Wolf boss với party scaling"""
    # Base stats
    base_stats = EnemyStats(
        hp=1200,
        defense=30,
        resistance=40,
        attack=80,
        slash=70,
        impact=5,
        pierce=5,
        crit_chance=0.20,
        crit_damage=1.5,
        status_chance=0.20
    )
    
    # Party scaling
    scaling_table = {1: 1.0, 2: 1.25, 3: 1.5, 4: 1.75, 5: 2.0}
    multiplier = scaling_table.get(party_size, 1.0)
    
    scaled_stats = EnemyStats(
        hp=int(base_stats.hp * multiplier),
        defense=int(base_stats.defense * multiplier),
        resistance=int(base_stats.resistance * multiplier),
        attack=int(base_stats.attack * multiplier),
        slash=int(base_stats.slash * multiplier),
        impact=int(base_stats.impact * multiplier),
        pierce=int(base_stats.pierce * multiplier),
        crit_chance=base_stats.crit_chance,
        crit_damage=base_stats.crit_damage,
        status_chance=base_stats.status_chance
    )
    
    attacks = [
        AttackPattern(name="Cào", damage_multiplier=0.6, hits_all=True, weight=30),
        AttackPattern(
            name="Gầm", 
            damage_multiplier=0.2, 
            hits_all=True,
            debuff_type="atk_down",
            debuff_value=0.20,
            debuff_duration=2,
            debuff_max_stacks=3,
            weight=30
        ),
        AttackPattern(
            name="Wolf's Assault", 
            damage_multiplier=2.5, 
            is_charging=True,
            special_text="NÓ ĐANG HÚ LÊN...",
            weight=40
        ),
    ]
    
    loot = LootTable(
        exp=400,
        gold=500,
        items=[
            LootItem("high_grade_meat", 0.50),
            LootItem("thick_hide", 0.50),
            LootItem("random_equipment_uncommon_legendary_lv5_10", 1.0),  # 100% drop
        ]
    )
    
    return EnemyDefinition(
        name="alpha_great_wolf",
        display_name="Alpha Great Wolf",
        level=10,
        stats=scaled_stats,
        attacks=attacks,
        loot=loot,
        area="area_1"
    )


# ============================================================================
# ELITE VARIANT CREATION
# ============================================================================

def create_elite_variant(base_enemy: EnemyDefinition) -> Tuple[EnemyDefinition, str]:
    """
    Tạo phiên bản elite của kẻ địch
    - 200% tất cả stats
    - +TS = 100% max HP
    - Đòn đánh chắc chắn gây status effect
    
    Returns:
        Tuple[EnemyDefinition, str] - (elite_enemy, elite_prefix)
    """
    # Random status effect cho elite
    status_types = [StatusEffect.FIRE, StatusEffect.ICE, StatusEffect.LIGHTNING, 
                    StatusEffect.SLASH, StatusEffect.IMPACT, StatusEffect.PIERCE]
    elite_status = random.choice(status_types)
    elite_prefix = elite_status.value.capitalize()
    
    # Scale stats 200%
    elite_stats = EnemyStats(
        hp=base_enemy.stats.hp * 2,
        ts=base_enemy.stats.hp * 2,  # TS = 100% max HP (sau khi scale)
        defense=base_enemy.stats.defense * 2,
        resistance=base_enemy.stats.resistance * 2,
        attack=base_enemy.stats.attack * 2,
        slash=base_enemy.stats.slash * 2,
        impact=base_enemy.stats.impact * 2,
        pierce=base_enemy.stats.pierce * 2,
        crit_chance=base_enemy.stats.crit_chance,
        crit_damage=base_enemy.stats.crit_damage,
        status_chance=base_enemy.stats.status_chance
    )
    
    # Modify attacks - guaranteed status effect
    elite_attacks = []
    for attack in base_enemy.attacks:
        elite_attack = AttackPattern(
            name=attack.name,
            damage_multiplier=attack.damage_multiplier,
            status_chance=1.0,  # 100% chance
            status_type=elite_status,
            hits_all=attack.hits_all,
            weight=attack.weight,
            special_text=attack.special_text,
            is_charging=attack.is_charging,
            debuff_type=attack.debuff_type,
            debuff_value=attack.debuff_value,
            debuff_duration=attack.debuff_duration,
            debuff_max_stacks=attack.debuff_max_stacks
        )
        elite_attacks.append(elite_attack)
    
    # Scale loot - 2x EXP, 2x gold
    elite_loot_items = []
    for item in base_enemy.loot.items:
        if "meat" in item.item_name.lower() or "hide" in item.item_name.lower() or "leather" in item.item_name.lower():
            # Triple quantity for materials
            elite_loot_items.append(LootItem(item.item_name, item.chance, quantity=item.quantity * 3))
        elif "equipment" in item.item_name:
            # Upgrade equipment rarity range to common-epic and guarantee drop
            new_item_name = item.item_name.replace("common_rare", "common_epic")
            elite_loot_items.append(LootItem(new_item_name, 1.0, quantity=1))  # 100% drop
        else:
            elite_loot_items.append(item)
    
    elite_loot = LootTable(
        exp=base_enemy.loot.exp * 2,
        gold=base_enemy.loot.gold * 2,
        items=elite_loot_items
    )
    
    elite_enemy = EnemyDefinition(
        name=base_enemy.name,
        display_name=base_enemy.display_name,
        level=base_enemy.level,
        stats=elite_stats,
        attacks=elite_attacks,
        loot=elite_loot,
        passive=base_enemy.passive,
        area=base_enemy.area
    )
    
    return elite_enemy, elite_prefix


# ============================================================================
# ENCOUNTER GENERATION
# ============================================================================

def spawn_encounter(area: str, level_range: Tuple[int, int]) -> List[Enemy]:
    """
    Spawn một encounter ngẫu nhiên
    
    Args:
        area: Khu vực (area_1, area_2, etc)
        level_range: Range level của kẻ địch (min, max)
    
    Returns:
        List[Enemy] - Danh sách kẻ địch trong encounter
    """
    # Roll elite chance
    is_elite = random.random() < 0.10  # 10% elite
    enemy_count = 1 if is_elite else random.randint(1, 5)  # Elite thường 1 con, normal 1-5
    
    # Choose enemy type and level
    if area == "area_1":
        min_lv, max_lv = level_range
        level = random.randint(min_lv, max_lv)
        
        # Select enemy based on level
        if level <= 3:
            base_def = create_boar(min(level, 3))
        elif level <= 4:
            base_def = create_cave_bat(min(max(level, 2), 4))
        elif level <= 6:
            base_def = create_slime(min(max(level, 4), 6))
        else:
            base_def = create_wolf(min(max(level, 5), 7))
        
        enemies = []
        for _ in range(enemy_count):
            if is_elite:
                elite_def, elite_prefix = create_elite_variant(base_def)
                enemy = Enemy(definition=elite_def, enemy_type=EnemyType.ELITE, elite_prefix=elite_prefix)
            else:
                enemy = Enemy(definition=base_def, enemy_type=EnemyType.NORMAL)
            enemies.append(enemy)
        
        return enemies
    
    return []


def spawn_boss(boss_name: str, party_size: int = 1) -> Enemy:
    """
    Spawn boss với party scaling
    
    Args:
        boss_name: Tên boss (alpha_great_wolf, etc)
        party_size: Số người trong party (1-5)
    
    Returns:
        Enemy - Boss instance
    """
    if boss_name == "alpha_great_wolf":
        boss_def = create_alpha_great_wolf(party_size)
        return Enemy(definition=boss_def, enemy_type=EnemyType.BOSS)
    
    return None


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_enemy_total_attack(enemy: Enemy) -> int:
    """Tính tổng sát thương của kẻ địch"""
    stats = enemy.definition.stats
    return stats.attack


def apply_slime_passive(damage: int, has_status_damage: bool) -> int:
    """
    Áp dụng passive của Slime - giảm 60% dmg nếu không có status damage
    
    Args:
        damage: Sát thương gốc
        has_status_damage: Có status damage trong đòn không
    
    Returns:
        int - Sát thương sau khi áp dụng passive
    """
    if not has_status_damage:
        return int(damage * 0.4)  # Giảm 60% = nhận 40%
    return damage
