"""
Races & Factions System - Hệ thống chủng tộc và phe phái
Mỗi race có passive ability riêng, mỗi faction có quan hệ với nhau
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Optional, List, Tuple
import random


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------
class FactionType(Enum):
    """4 phe phái chính"""
    THE_ALLIANCE = "The Alliance"
    THE_BLOODBOUND = "The Bloodbound"
    FANG_AND_CLAW = "Fang and Claw"
    THE_UNDERWORLD = "The Underworld"


class RaceType(Enum):
    """12 chủng tộc"""
    # The Alliance
    HUMAN = "Human"
    ELF = "Elf"
    DWARF = "Dwarf"
    
    # The Bloodbound
    ORC = "Orc"
    BLOOD_ELF = "Blood Elf"
    TROLL = "Troll"
    
    # Fang and Claw
    BEASTMAN = "Beastman"
    LIZARDMAN = "Lizardman"
    FISHMAN = "Fishman"
    
    # The Underworld
    SKELETON = "Skeleton"
    UNDEAD = "Undead"
    GHOUL = "Ghoul"


# ---------------------------------------------------------------------------
# Faction Relationships
# ---------------------------------------------------------------------------
FACTION_RELATIONSHIPS = {
    FactionType.THE_ALLIANCE: {
        "enemy": FactionType.THE_BLOODBOUND,
        "description": "Họ yêu hòa bình nhưng sẽ không khoan nhượng cho những kẻ phá hoại hòa bình của họ."
    },
    FactionType.THE_BLOODBOUND: {
        "enemy": FactionType.THE_ALLIANCE,
        "description": "Họ tôn thờ chiến tranh, họ coi các vết sẹo là huân chương, máu đổ xuống từ chiến tranh là vinh quang. Họ luôn mong muốn cái chết của mình trên chiến trận."
    },
    FactionType.FANG_AND_CLAW: {
        "enemy": FactionType.THE_UNDERWORLD,
        "description": "Họ tôn thờ sự sống, họ trân trọng những sinh mạng và cách chúng được sinh ra và chết đi một cách tự nhiên, nếu có thế lực đe dọa đến dòng chảy sự sống họ sẽ đến và ngăn chặn nó."
    },
    FactionType.THE_UNDERWORLD: {
        "enemy": FactionType.FANG_AND_CLAW,
        "description": "Họ là những đã chết nhưng mang một niềm oán hận, căm thù ngút trời khiến họ đồi mồ sống dậy, giờ đây liệu họ sẽ nắm lấy cơ hội này để sống một cuộc đời thứ hai thật ý nghĩa hay mang nỗi căm hờn, oán giận ấy lan tỏa và phá hủy tất cả những gì cản đường họ trả thù?"
    }
}


# Race to Faction mapping
RACE_FACTION_MAP = {
    RaceType.HUMAN: FactionType.THE_ALLIANCE,
    RaceType.ELF: FactionType.THE_ALLIANCE,
    RaceType.DWARF: FactionType.THE_ALLIANCE,
    
    RaceType.ORC: FactionType.THE_BLOODBOUND,
    RaceType.BLOOD_ELF: FactionType.THE_BLOODBOUND,
    RaceType.TROLL: FactionType.THE_BLOODBOUND,
    
    RaceType.BEASTMAN: FactionType.FANG_AND_CLAW,
    RaceType.LIZARDMAN: FactionType.FANG_AND_CLAW,
    RaceType.FISHMAN: FactionType.FANG_AND_CLAW,
    
    RaceType.SKELETON: FactionType.THE_UNDERWORLD,
    RaceType.UNDEAD: FactionType.THE_UNDERWORLD,
    RaceType.GHOUL: FactionType.THE_UNDERWORLD,
}


# ---------------------------------------------------------------------------
# Racial Passive Abilities
# ---------------------------------------------------------------------------
@dataclass
class RacialPassive:
    """Lưu trữ thông tin passive của race"""
    race: RaceType
    name: str
    description: str
    
    # Stats modifiers (áp dụng 1 lần khi tạo character)
    drop_rate_bonus: float = 0.0      # Human: +30%
    stamina_multiplier: float = 1.0   # Dwarf: x2
    all_resistance_bonus: int = 0     # Undead: +100
    
    # Combat state tracking (cập nhật mỗi turn)
    turns_elapsed: int = 0            # Beastman counter
    
    def reset_combat_state(self):
        """Reset các biến theo dõi combat khi bắt đầu combat mới"""
        self.turns_elapsed = 0


# Định nghĩa passive cho từng race
RACIAL_PASSIVES = {
    # ===== THE ALLIANCE =====
    RaceType.HUMAN: RacialPassive(
        race=RaceType.HUMAN,
        name="Fortune's Favor",
        description="Tăng 30% tỉ lệ rơi đồ",
        drop_rate_bonus=0.30
    ),
    
    RaceType.ELF: RacialPassive(
        race=RaceType.ELF,
        name="Mana Shield",
        description="Tạo TS bằng với lượng mana tối đa hiện có",
        # Áp dụng runtime: TS = current_max_mp
    ),
    
    RaceType.DWARF: RacialPassive(
        race=RaceType.DWARF,
        name="Ironclad Endurance",
        description="Tăng 100% thể lực",
        stamina_multiplier=2.0
    ),
    
    # ===== THE BLOODBOUND =====
    RaceType.ORC: RacialPassive(
        race=RaceType.ORC,
        name="Bloodrage",
        description="Máu càng ít tấn công càng cao (max 50% ATK tại 25% HP)",
        # Formula: ATK_bonus = min(50%, (100 - hp_percent) / 1.5)
        # Tại 25% HP: (100-25)/1.5 = 50%
        # Tại 100% HP: 0%
    ),
    
    RaceType.BLOOD_ELF: RacialPassive(
        race=RaceType.BLOOD_ELF,
        name="Blood Magic",
        description="Chuyển đổi tất cả mana thành máu và sử dụng máu để xài skill",
        # Áp dụng khi tạo character: max_hp += max_mp, max_mp = 0
        # Skills cost HP instead of MP
    ),
    
    RaceType.TROLL: RacialPassive(
        race=RaceType.TROLL,
        name="Regeneration",
        description="Hồi phục 8% máu tối đa mỗi turn",
        # Áp dụng mỗi turn: hp += max_hp * 0.08
    ),
    
    # ===== FANG AND CLAW =====
    RaceType.BEASTMAN: RacialPassive(
        race=RaceType.BEASTMAN,
        name="Primal Fury",
        description="Mỗi turn tăng 10% tấn công cơ bản (max 50%)",
        # Formula: ATK_bonus = min(50%, turns_elapsed * 10%)
    ),
    
    RaceType.LIZARDMAN: RacialPassive(
        race=RaceType.LIZARDMAN,
        name="Scaled Armor",
        description="HP cao thì DEF cao (max 50% DEF tại >26% HP, <25% HP không buff)",
        # Formula: 
        # if hp_percent <= 25%: def_bonus = 0
        # elif hp_percent >= 100%: def_bonus = 50%
        # else: def_bonus = (hp_percent - 26) / 74 * 49 + 1  # Linear from 1% at 26% HP to 50% at 100% HP
    ),
    
    RaceType.FISHMAN: RacialPassive(
        race=RaceType.FISHMAN,
        name="Tidal Force",
        description="Tăng 10% khả năng gây choáng",
        # Áp dụng khi calculate stun: base_stun_chance + 10%
    ),
    
    # ===== THE UNDERWORLD =====
    RaceType.SKELETON: RacialPassive(
        race=RaceType.SKELETON,
        name="Boneshield",
        description="Miễn nhiễm slash DoT và giảm 25% sát thương nhận vào",
        # Áp dụng: slash DoT = 0, all incoming damage * 0.75
    ),
    
    RaceType.UNDEAD: RacialPassive(
        race=RaceType.UNDEAD,
        name="Death's Blessing",
        description="Tăng 100% tất cả resistance",
        all_resistance_bonus=100
    ),
    
    RaceType.GHOUL: RacialPassive(
        race=RaceType.GHOUL,
        name="Toxic Bite",
        description="50% chance áp dụng toxic effect, bỏ qua resistance (nếu vũ khí có toxic thì +50% vào base chance)",
        # Áp dụng khi calculate effect application:
        # Base toxic chance = 50% (bypass resistance)
        # If weapon has toxic: total = base_weapon_toxic_chance + 50%
    ),
}


# ---------------------------------------------------------------------------
# Character Race & Faction
# ---------------------------------------------------------------------------
@dataclass
class CharacterRace:
    """Thông tin race và faction của character"""
    race: RaceType
    faction: FactionType = field(init=False)
    passive: RacialPassive = field(init=False)
    
    def __post_init__(self):
        """Tự động gán faction và passive"""
        self.faction = RACE_FACTION_MAP[self.race]
        self.passive = RACIAL_PASSIVES[self.race]
    
    def get_enemy_faction(self) -> FactionType:
        """Lấy faction thù địch"""
        return FACTION_RELATIONSHIPS[self.faction]["enemy"]
    
    def is_enemy_with(self, other_race: 'CharacterRace') -> bool:
        """Kiểm tra có phải thù địch với race khác không"""
        return other_race.faction == self.get_enemy_faction()
    
    # -----------------------------------------------------------------------
    # Passive Ability Calculations
    # -----------------------------------------------------------------------
    
    def apply_static_bonuses(self, character) -> Dict:
        """Áp dụng các bonus tĩnh khi tạo character (chỉ gọi 1 lần)"""
        from stats import CharacterStats
        from character_progression import CharacterProgression
        
        report = {"race": self.race.value, "bonuses": []}
        
        # Human: +30% drop rate
        if self.race == RaceType.HUMAN:
            if character.progression:
                character.progression.drop_rate += self.passive.drop_rate_bonus
                report["bonuses"].append(f"+30% drop rate")
        
        # Elf: TS = max_mp (áp dụng runtime, không phải static)
        if self.race == RaceType.ELF:
            report["bonuses"].append(f"TS = max_mp (runtime)")
        
        # Dwarf: x2 stamina
        if self.race == RaceType.DWARF:
            if character.progression:
                character.progression.stamina = int(character.progression.stamina * self.passive.stamina_multiplier)
                report["bonuses"].append(f"x2 stamina")
        
        # Blood Elf: Convert MP to HP
        if self.race == RaceType.BLOOD_ELF:
            mp_to_hp = character.max_mp
            character.max_hp += mp_to_hp
            character.hp += mp_to_hp
            character.max_mp = 0
            character.mp = 0
            report["bonuses"].append(f"Converted {mp_to_hp} MP to HP")
        
        # Undead: +100 resistance cho vật lý và hiệu ứng cơ bản
        if self.race == RaceType.UNDEAD:
            for res_attr in ["resistance_slash", "resistance_impact", "resistance_pierce",
                           "resistance_fire", "resistance_poison", "resistance_electric", 
                           "resistance_frost"]:
                current = getattr(character, res_attr, 0)
                setattr(character, res_attr, current + self.passive.all_resistance_bonus)
            report["bonuses"].append(f"+100 base & physical resistance")
        
        return report
    
    def get_damage_multiplier(self, character) -> float:
        """Lấy damage multiplier từ racial passive (Orc, Beastman)"""
        multiplier = 1.0
        
        # Orc: Bloodrage - max 50% ATK tại 25% HP
        if self.race == RaceType.ORC:
            hp_percent = (character.hp / character.max_hp) * 100 if character.max_hp > 0 else 100
            # Formula: bonus = (100 - hp_percent) / 1.5
            # Tại 25% HP: (100-25)/1.5 = 50%
            # Tại 100% HP: 0%
            bonus = min(0.50, (100 - hp_percent) / 150)
            multiplier += bonus
        
        # Beastman: +10% per turn, max 50%
        if self.race == RaceType.BEASTMAN:
            bonus = min(0.50, self.passive.turns_elapsed * 0.10)
            multiplier += bonus
        
        return multiplier
    
    def get_defense_multiplier(self, character) -> float:
        """Lấy defense multiplier từ racial passive (Lizardman)"""
        multiplier = 1.0
        
        # Lizardman: HP >26% → DEF bonus (max 50%)
        if self.race == RaceType.LIZARDMAN:
            hp_percent = (character.hp / character.max_hp) * 100 if character.max_hp > 0 else 100
            if hp_percent <= 25:
                bonus = 0.0
            elif hp_percent >= 100:
                bonus = 0.50
            else:
                # Linear from 1% at 26% HP to 50% at 100% HP
                bonus = ((hp_percent - 26) / 74) * 0.49 + 0.01
            multiplier += bonus
        
        return multiplier
    
    def get_incoming_damage_multiplier(self, character) -> float:
        """Lấy incoming damage multiplier (Skeleton: -25%)"""
        multiplier = 1.0
        
        # Skeleton: -25% all incoming damage
        if self.race == RaceType.SKELETON:
            multiplier *= 0.75
        
        return multiplier
    
    def process_turn_start(self, character) -> Dict:
        """Xử lý các effect khi bắt đầu turn (Troll regen, Beastman counter)"""
        report = {"race": self.race.value, "effects": []}
        
        # Troll: Hồi 8% max HP
        if self.race == RaceType.TROLL:
            heal_amount = int(character.max_hp * 0.08)
            character.hp = min(character.hp + heal_amount, character.max_hp)
            report["effects"].append(f"Regenerated {heal_amount} HP")
        
        # Beastman: Increment turn counter
        if self.race == RaceType.BEASTMAN:
            self.passive.turns_elapsed += 1
            current_bonus = min(0.50, self.passive.turns_elapsed * 0.10)
            report["effects"].append(f"Primal Fury: +{current_bonus*100:.0f}% ATK (turn {self.passive.turns_elapsed})")
        
        # Elf: Update TS = max_mp
        if self.race == RaceType.ELF:
            character.temporary_shield = character.max_mp
            report["effects"].append(f"Mana Shield: TS = {character.max_mp}")
        
        return report
    
    def modify_slash_dot(self, dot_damage: float) -> float:
        """Modify slash DoT damage (Skeleton: immune)"""
        # Skeleton: miễn nhiễm slash DoT
        if self.race == RaceType.SKELETON:
            return 0.0
        return dot_damage
    
    def get_stun_bonus(self) -> float:
        """Lấy stun chance bonus (Fishman: +10%)"""
        if self.race == RaceType.FISHMAN:
            return 0.10
        return 0.0
    
    def calculate_ghoul_toxic_chance(self, base_weapon_toxic_chance: float, weapon_has_toxic: bool) -> Tuple[float, bool]:
        """
        Tính toxic application chance cho Ghoul.
        
        Returns:
            (final_chance, bypass_resistance)
        """
        if self.race != RaceType.GHOUL:
            return (base_weapon_toxic_chance, False)
        
        # Ghoul passive: 50% base chance (bypass resistance)
        ghoul_base = 0.50
        
        if weapon_has_toxic:
            # Nếu vũ khí có toxic: base_weapon_chance + 50%
            final_chance = base_weapon_toxic_chance + ghoul_base
        else:
            # Nếu không có toxic: 50% (bypass resistance)
            final_chance = ghoul_base
        
        return (final_chance, True)  # True = bypass resistance
    
    # -----------------------------------------------------------------------
    # Info
    # -----------------------------------------------------------------------
    
    def get_info(self) -> str:
        """Lấy thông tin race và faction"""
        faction_info = FACTION_RELATIONSHIPS[self.faction]
        enemy = faction_info["enemy"].value
        
        info = f"""
╔═══════════════════════════════╗
║      RACE & FACTION INFO      ║
╚═══════════════════════════════╝

🧬 Race:    {self.race.value}
⚔️  Faction: {self.faction.value}
🎯 Enemy:   {enemy}

**Faction Description:**
{faction_info['description']}

**Racial Passive: {self.passive.name}**
{self.passive.description}
"""
        return info
    
    def __str__(self) -> str:
        return self.get_info()


# ---------------------------------------------------------------------------
# Example/Test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 70)
    print("RACES & FACTIONS SYSTEM")
    print("=" * 70)
    
    # Hiển thị tất cả races và passives
    print("\n📋 ALL RACES BY FACTION:\n")
    
    for faction in FactionType:
        print(f"\n⚔️  {faction.value}")
        print("━" * 70)
        print(FACTION_RELATIONSHIPS[faction]["description"])
        print()
        
        races = [race for race, fac in RACE_FACTION_MAP.items() if fac == faction]
        for race in races:
            passive = RACIAL_PASSIVES[race]
            print(f"  🧬 {race.value}")
            print(f"     Passive: {passive.name}")
            print(f"     {passive.description}")
            print()
    
    # Test faction relationships
    print("\n" + "=" * 70)
    print("FACTION RELATIONSHIPS TEST")
    print("=" * 70)
    
    human = CharacterRace(RaceType.HUMAN)
    orc = CharacterRace(RaceType.ORC)
    beastman = CharacterRace(RaceType.BEASTMAN)
    skeleton = CharacterRace(RaceType.SKELETON)
    
    print(f"\n{human.race.value} ({human.faction.value})")
    print(f"  Enemy with {orc.race.value}? {human.is_enemy_with(orc)}")
    print(f"  Enemy with {beastman.race.value}? {human.is_enemy_with(beastman)}")
    print(f"  Enemy with {skeleton.race.value}? {human.is_enemy_with(skeleton)}")
    
    print(f"\n{beastman.race.value} ({beastman.faction.value})")
    print(f"  Enemy with {skeleton.race.value}? {beastman.is_enemy_with(skeleton)}")
    print(f"  Enemy with {human.race.value}? {beastman.is_enemy_with(human)}")
    print(f"  Enemy with {orc.race.value}? {beastman.is_enemy_with(orc)}")
    
    # Test passive calculations
    print("\n" + "=" * 70)
    print("PASSIVE ABILITY CALCULATIONS TEST")
    print("=" * 70)
    
    from stats import CharacterStats
    from character_progression import CharacterProgression
    
    # Test Orc Bloodrage
    print("\n🩸 ORC BLOODRAGE TEST:")
    char_orc = CharacterStats(hp=100, max_hp=100)
    orc_race = CharacterRace(RaceType.ORC)
    
    for hp in [100, 75, 50, 25, 10]:
        char_orc.hp = hp
        mult = orc_race.get_damage_multiplier(char_orc)
        print(f"  HP: {hp}/100 ({hp}%) → ATK multiplier: {mult:.2f} (+{(mult-1)*100:.0f}%)")
    
    # Test Lizardman Scaled Armor
    print("\n🦎 LIZARDMAN SCALED ARMOR TEST:")
    char_lizard = CharacterStats(hp=100, max_hp=100, defense=100)
    lizard_race = CharacterRace(RaceType.LIZARDMAN)
    
    for hp in [100, 75, 50, 26, 25, 10]:
        char_lizard.hp = hp
        mult = lizard_race.get_defense_multiplier(char_lizard)
        print(f"  HP: {hp}/100 ({hp}%) → DEF multiplier: {mult:.2f} (+{(mult-1)*100:.0f}%)")
    
    # Test Beastman Primal Fury
    print("\n🐺 BEASTMAN PRIMAL FURY TEST:")
    char_beast = CharacterStats()
    beast_race = CharacterRace(RaceType.BEASTMAN)
    
    for turn in range(7):
        mult = beast_race.get_damage_multiplier(char_beast)
        print(f"  Turn {turn}: ATK multiplier: {mult:.2f} (+{(mult-1)*100:.0f}%)")
        beast_race.passive.turns_elapsed += 1
    
    # Test Ghoul Toxic Bite
    print("\n🧟 GHOUL TOXIC BITE TEST:")
    ghoul_race = CharacterRace(RaceType.GHOUL)
    
    # Case 1: Weapon không có toxic
    chance, bypass = ghoul_race.calculate_ghoul_toxic_chance(0.0, False)
    print(f"  No toxic weapon: {chance*100:.0f}% chance (bypass res: {bypass})")
    
    # Case 2: Weapon có toxic với 5% base chance
    chance, bypass = ghoul_race.calculate_ghoul_toxic_chance(0.05, True)
    print(f"  Weapon has 5% toxic: {chance*100:.0f}% chance (bypass res: {bypass})")
    
    # Case 3: Weapon có toxic với 30% base chance
    chance, bypass = ghoul_race.calculate_ghoul_toxic_chance(0.30, True)
    print(f"  Weapon has 30% toxic: {chance*100:.0f}% chance (bypass res: {bypass})")
    
    print("\n✅ All tests completed!")
