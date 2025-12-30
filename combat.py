from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import random
from skills import Skill, SkillManager, ALL_SKILLS, SkillTarget, SkillType


class CombatAction(Enum):
    """Hành động trong combat"""
    FIGHT = "Fight"
    SKILL = "Skill"
    ITEM = "Item"
    ESCAPE = "Escape"


@dataclass
class StatusEffect:
    """Hiệu ứng trạng thái"""
    effect_type: str  # fire, poison, frost, stun, taunt, etc.
    duration: int  # Số turn còn lại
    value: float = 0.0  # Giá trị effect (damage, heal, buff%)
    source_id: str = ""  # ID của người tạo effect


@dataclass
class CombatStats:
    """Stats trong combat"""
    max_hp: int
    current_hp: int
    max_mana: int
    current_mana: int
    physical_attack: int
    magic_attack: int
    defense: int
    temporary_shield: int = 100  # Khiên tạm thời (khởi đầu 100)
    max_shield: int = 100  # TS tối đa
    shield_regen_percent: float = 0.03  # 3% TS tối đa mỗi turn
    
    # Buffs/Debuffs (multiplier, ví dụ: 1.5 = +50%, 0.8 = -20%)
    attack_multiplier: float = 1.0
    defense_multiplier: float = 1.0
    
    # Stacks
    stance_attack_stacks: int = 0
    stance_defend_stacks: int = 0
    focus_active: bool = False
    fury_roar_stacks: int = 0
    
    # Special states
    evasion_chance: float = 0.0
    guaranteed_dodges: int = 0
    immunity_turns: int = 0
    parry_active: bool = False
    pain_and_gain_turns: int = 0
    cheat_death_available: bool = True
    
    # Status effects
    status_effects: List[StatusEffect] = field(default_factory=list)


@dataclass
class Combatant:
    """Người/Quái trong combat"""
    combatant_id: str
    name: str
    is_player: bool
    stats: CombatStats
    skills: Optional[SkillManager] = None
    position: int = 0  # Vị trí trong party (0-4)
    character_stats: Optional[object] = None  # Reference to CharacterStats for rune effects
    weapon_stats: Optional[object] = None  # Reference to WeaponStats for crit/status
    
    def is_alive(self) -> bool:
        """Check còn sống không"""
        return self.stats.current_hp > 0
    
    def take_damage(self, damage: int, attacker_id: str = "") -> Tuple[int, bool, List[str]]:
        """
        Nhận sát thương
        
        Returns:
            (actual_damage, dodged, messages)
        """
        messages = []
        
        # Check immunity
        if self.stats.immunity_turns > 0:
            messages.append(f"⚔️ {self.name} đang miễn nhiễm sát thương!")
            return 0, False, messages
        
        # Check guaranteed dodge
        if self.stats.guaranteed_dodges > 0:
            self.stats.guaranteed_dodges -= 1
            messages.append(f"💨 {self.name} né tránh hoàn toàn! ({self.stats.guaranteed_dodges} lần còn lại)")
            return 0, True, messages
        
        # Check evasion chance
        if self.stats.evasion_chance > 0:
            if random.random() < self.stats.evasion_chance:
                messages.append(f"💨 {self.name} né tránh!")
                return 0, True, messages
        
        # Apply defense
        damage = max(1, int(damage * (1.0 - self.stats.defense / (self.stats.defense + 100))))
        
        # Apply defense multiplier
        damage = int(damage * (2.0 - self.stats.defense_multiplier))
        
        # Parry effect
        if self.stats.parry_active:
            damage = int(damage * 0.5)
            messages.append(f"🛡️ {self.name} đang parry! Giảm 50% sát thương")
        
        # Shield absorb
        if self.stats.temporary_shield > 0:
            if self.stats.temporary_shield >= damage:
                self.stats.temporary_shield -= damage
                messages.append(f"🛡️ Khiên hấp thụ {damage} sát thương (Còn: {self.stats.temporary_shield})")
                return 0, False, messages
            else:
                damage -= self.stats.temporary_shield
                messages.append(f"🛡️ Khiên bị phá vỡ! Hấp thụ {self.stats.temporary_shield} sát thương")
                self.stats.temporary_shield = 0
        
        # Take damage
        actual_damage = min(damage, self.stats.current_hp)
        self.stats.current_hp -= actual_damage
        
        messages.append(f"💥 {self.name} nhận {actual_damage} sát thương! (HP: {self.stats.current_hp}/{self.stats.max_hp})")
        
        # Pain and Gain
        if self.stats.pain_and_gain_turns > 0:
            heal = int(self.stats.max_hp * 0.04)
            self.stats.current_hp = min(self.stats.max_hp, self.stats.current_hp + heal)
            messages.append(f"💚 Pain and Gain: {self.name} hồi {heal} HP!")
        
        # Check death
        if self.stats.current_hp <= 0:
            # Cheat death
            if self.stats.cheat_death_available and not self.is_player:
                self.stats.current_hp = int(self.stats.max_hp * 0.08)
                self.stats.cheat_death_available = False
                messages.append(f"💀 {self.name} kích hoạt Cheat Death! Hồi 8% HP!")
            else:
                messages.append(f"☠️ {self.name} đã chết!")
        
        return actual_damage, False, messages
    
    def heal(self, amount: int) -> Tuple[int, List[str]]:
        """
        Hồi máu
        
        Returns:
            (actual_heal, messages)
        """
        messages = []
        
        if self.stats.current_hp >= self.stats.max_hp:
            messages.append(f"💚 {self.name} đã đầy máu!")
            return 0, messages
        
        actual_heal = min(amount, self.stats.max_hp - self.stats.current_hp)
        self.stats.current_hp += actual_heal
        
        messages.append(f"💚 {self.name} hồi {actual_heal} HP! (HP: {self.stats.current_hp}/{self.stats.max_hp})")
        
        return actual_heal, messages
    
    def restore_mana(self, amount: int) -> Tuple[int, List[str]]:
        """
        Hồi mana
        
        Returns:
            (actual_restore, messages)
        """
        messages = []
        
        if self.stats.current_mana >= self.stats.max_mana:
            messages.append(f"💙 {self.name} đã đầy mana!")
            return 0, messages
        
        actual_restore = min(amount, self.stats.max_mana - self.stats.current_mana)
        self.stats.current_mana += actual_restore
        
        messages.append(f"💙 {self.name} hồi {actual_restore} mana! (MP: {self.stats.current_mana}/{self.stats.max_mana})")
        
        return actual_restore, messages
    
    def add_status_effect(self, effect: StatusEffect) -> List[str]:
        """Thêm status effect"""
        messages = []
        
        # Check if already has same effect
        existing = next((e for e in self.stats.status_effects if e.effect_type == effect.effect_type), None)
        
        if existing:
            # Refresh duration
            existing.duration = max(existing.duration, effect.duration)
            messages.append(f"🔄 {self.name}: {effect.effect_type} được làm mới!")
        else:
            self.stats.status_effects.append(effect)
            messages.append(f"🌟 {self.name} bị {effect.effect_type}!")
        
        return messages
    
    def process_turn_start(self) -> List[str]:
        """Xử lý đầu turn (buffs, status effects, etc.)"""
        messages = []
        
        # Innate magic passive
        if self.skills:
            available_skills = [ALL_SKILLS[sid] for sid in self.skills.equipped_skills if sid in ALL_SKILLS]
            has_innate_magic = any(s.skill_id == "innate_magic" for s in available_skills)
            
            if has_innate_magic:
                mana_restore = int(self.stats.max_mana * 0.05)
                _, msg = self.restore_mana(mana_restore)
                messages.extend([f"✨ Innate Magic: {m}" for m in msg])
        
        return messages
    
    def process_turn_end(self) -> List[str]:
        """Xử lý cuối turn"""
        messages = []
        
        # Rune effects: HP restoration
        if self.character_stats and hasattr(self.character_stats, 'rune_hp_restore_percent'):
            hp_restore = int(self.stats.max_hp * self.character_stats.rune_hp_restore_percent)
            if hp_restore > 0:
                _, msg = self.heal(hp_restore)
                messages.extend([f"💚 Restoration rune: {m}" for m in msg])
        
        # Rune effects: MP restoration
        if self.character_stats and hasattr(self.character_stats, 'rune_mana_restore_percent'):
            mp_restore = int(self.stats.max_mana * self.character_stats.rune_mana_restore_percent)
            if mp_restore > 0:
                _, msg = self.restore_mana(mp_restore)
                messages.extend([f"💙 Absorb Mana rune: {m}" for m in msg])
        
        # Rune effects: Blood Shield (TS from HP, capped at 100% HP)
        if self.character_stats and hasattr(self.character_stats, 'blood_shield_percent'):
            blood_shield = int(self.stats.max_hp * self.character_stats.blood_shield_percent)
            if blood_shield > 0:
                cap = self.stats.max_hp  # Max TS from blood shield = 100% HP
                old_shield = self.stats.temporary_shield
                self.stats.temporary_shield = min(cap, self.stats.temporary_shield + blood_shield)
                added = self.stats.temporary_shield - old_shield
                if added > 0:
                    messages.append(f"🩸 Blood Shield: +{added} TS! (Total: {self.stats.temporary_shield})")
        
        # Rune effects: Arcane Shield (TS from MP, capped at 100% MP)
        if self.character_stats and hasattr(self.character_stats, 'arcane_shield_percent'):
            arcane_shield = int(self.stats.max_mana * self.character_stats.arcane_shield_percent)
            if arcane_shield > 0:
                cap = self.stats.max_mana  # Max TS from arcane shield = 100% MP
                old_shield = self.stats.temporary_shield
                self.stats.temporary_shield = min(cap, self.stats.temporary_shield + arcane_shield)
                added = self.stats.temporary_shield - old_shield
                if added > 0:
                    messages.append(f"🔮 Arcane Shield: +{added} TS! (Total: {self.stats.temporary_shield})")
        
        # Shield regen (3% max shield mỗi turn)
        shield_regen = int(self.stats.max_shield * self.stats.shield_regen_percent)
        self.stats.temporary_shield = min(self.stats.max_shield, self.stats.temporary_shield + shield_regen)
        if shield_regen > 0 and self.stats.temporary_shield < self.stats.max_shield:
            messages.append(f"🛡️ {self.name}: Shield phục hồi {shield_regen}! (Total: {self.stats.temporary_shield}/{self.stats.max_shield})")
        
        # Decrease buffs/debuffs duration
        if self.stats.immunity_turns > 0:
            self.stats.immunity_turns -= 1
            if self.stats.immunity_turns == 0:
                messages.append(f"🛡️ {self.name}: Miễn nhiễm đã hết!")
        
        if self.stats.pain_and_gain_turns > 0:
            self.stats.pain_and_gain_turns -= 1
            if self.stats.pain_and_gain_turns == 0:
                messages.append(f"💪 {self.name}: Pain and Gain đã hết!")
        
        # Reset parry (chỉ 1 turn)
        if self.stats.parry_active:
            self.stats.parry_active = False
            messages.append(f"🛡️ {self.name}: Parry đã hết!")
        
        # Process status effects
        effects_to_remove = []
        for effect in self.stats.status_effects:
            effect.duration -= 1
            
            # Process damage over time
            if effect.effect_type in ["fire", "poison"]:
                dot_damage = int(effect.value)
                self.stats.current_hp = max(0, self.stats.current_hp - dot_damage)
                messages.append(f"🔥 {self.name} nhận {dot_damage} sát thương từ {effect.effect_type}!")
            
            if effect.duration <= 0:
                effects_to_remove.append(effect)
                messages.append(f"✨ {self.name}: {effect.effect_type} đã hết!")
        
        # Remove expired effects
        for effect in effects_to_remove:
            self.stats.status_effects.remove(effect)
        
        return messages


@dataclass
class CombatState:
    """Trạng thái combat"""
    turn: int = 1
    player_party: List[Combatant] = field(default_factory=list)
    enemy_party: List[Combatant] = field(default_factory=list)
    combat_log: List[str] = field(default_factory=list)
    is_active: bool = True
    
    def log(self, message: str):
        """Thêm log"""
        self.combat_log.append(message)
        print(message)
    
    def get_alive_players(self) -> List[Combatant]:
        """Lấy players còn sống"""
        return [c for c in self.player_party if c.is_alive()]
    
    def get_alive_enemies(self) -> List[Combatant]:
        """Lấy enemies còn sống"""
        return [c for c in self.enemy_party if c.is_alive()]
    
    def check_combat_end(self) -> Optional[str]:
        """
        Check xem combat đã kết thúc chưa
        
        Returns:
            "victory", "defeat", hoặc None nếu chưa kết thúc
        """
        if len(self.get_alive_players()) == 0:
            return "defeat"
        
        if len(self.get_alive_enemies()) == 0:
            return "victory"
        
        return None
    
    def select_random_target(self, party: List[Combatant], exclude_taunt: bool = False) -> Optional[Combatant]:
        """
        Chọn target ngẫu nhiên trong party
        
        Args:
            party: Party để chọn
            exclude_taunt: Nếu True, ưu tiên target có taunt
        """
        alive = [c for c in party if c.is_alive()]
        
        if not alive:
            return None
        
        # Check for taunt
        if not exclude_taunt:
            taunted = [c for c in alive if any(e.effect_type == "taunt" for e in c.stats.status_effects)]
            if taunted:
                return random.choice(taunted)
        
        # Random target
        return random.choice(alive)
    
    def execute_skill(self, caster: Combatant, skill: Skill, targets: List[Combatant]) -> List[str]:
        """
        Thực hiện skill
        
        Returns:
            List of messages
        """
        messages = []
        
        # Check mana (apply Efficiency rune reduction)
        mana_cost = skill.get_mana_cost(caster.stats.max_mana)
        if caster.character_stats and hasattr(caster.character_stats, 'mana_cost_reduction_percent'):
            reduction = caster.character_stats.mana_cost_reduction_percent
            mana_cost = int(mana_cost * (1.0 - reduction))
            mana_cost = max(0, mana_cost)  # Can't be negative
        
        if caster.stats.current_mana < mana_cost:
            messages.append(f"❌ {caster.name} không đủ mana! (Cần {mana_cost}, có {caster.stats.current_mana})")
            return messages
        
        # Pay mana
        caster.stats.current_mana -= mana_cost
        messages.append(f"⚡ {caster.name} sử dụng {skill.name}! (Mana: {caster.stats.current_mana}/{caster.stats.max_mana})")
        
        effects = skill.effects
        
        # Self buffs
        if skill.target_type == SkillTarget.SELF:
            # Stance: Attack
            if skill.skill_id == "stance_attack":
                if caster.stats.stance_attack_stacks < skill.max_stacks:
                    caster.stats.stance_attack_stacks += 1
                    caster.stats.attack_multiplier = 1.0 + (caster.stats.stance_attack_stacks * 0.5)
                    messages.append(f"⚔️ {caster.name} tăng attack! (Stack: {caster.stats.stance_attack_stacks}/{skill.max_stacks})")
                else:
                    messages.append(f"⚔️ {caster.name} đã max stack attack!")
            
            # Stance: Defend
            elif skill.skill_id == "stance_defend":
                if caster.stats.stance_defend_stacks < skill.max_stacks:
                    caster.stats.stance_defend_stacks += 1
                    caster.stats.defense_multiplier = 1.0 + (caster.stats.stance_defend_stacks * 0.5)
                    messages.append(f"🛡️ {caster.name} tăng defense! (Stack: {caster.stats.stance_defend_stacks}/{skill.max_stacks})")
                else:
                    messages.append(f"🛡️ {caster.name} đã max stack defense!")
            
            # Stance: Parry
            elif skill.skill_id == "stance_parry":
                caster.stats.parry_active = True
                messages.append(f"🛡️ {caster.name} vào tư thế Parry!")
            
            # Focus
            elif skill.skill_id == "focus":
                caster.stats.focus_active = True
                messages.append(f"🎯 {caster.name} đang tập trung! (Đòn tiếp theo x2 damage)")
            
            # Evasion
            elif skill.skill_id == "evasion":
                caster.stats.evasion_chance = effects.evasion_chance
                messages.append(f"💨 {caster.name} tăng {effects.evasion_chance*100}% né tránh trong {effects.evasion_duration} turn!")
            
            # Instinct
            elif skill.skill_id == "instinct":
                caster.stats.guaranteed_dodges = effects.guaranteed_dodge
                messages.append(f"💨 {caster.name} sẽ né {effects.guaranteed_dodge} đòn chắc chắn!")
            
            # Magic Shield
            elif skill.skill_id == "magic_shield":
                shield = int(caster.stats.max_mana * effects.shield_percent)
                caster.stats.temporary_shield = min(caster.stats.max_shield, caster.stats.temporary_shield + shield)
                messages.append(f"🛡️ {caster.name} tạo khiên {shield}! (Total: {caster.stats.temporary_shield}/{caster.stats.max_shield})")
            
            # Meditation
            elif skill.skill_id == "meditation":
                mana_restore = int(caster.stats.max_mana * effects.mana_restore_percent)
                _, msg = caster.restore_mana(mana_restore)
                messages.extend(msg)
            
            # Pray
            elif skill.skill_id == "pray":
                hp_restore = int(caster.stats.max_hp * effects.heal_percent)
                mp_restore = int(caster.stats.max_mana * effects.mana_restore_percent)
                _, msg1 = caster.heal(hp_restore)
                _, msg2 = caster.restore_mana(mp_restore)
                messages.extend(msg1 + msg2)
            
            # Pain and Gain
            elif skill.skill_id == "pain_and_gain":
                caster.stats.pain_and_gain_turns = effects.buff_duration
                messages.append(f"💪 {caster.name} kích hoạt Pain and Gain! ({effects.buff_duration} turns)")
            
            # Spiked Wall
            elif skill.skill_id == "spiked_wall":
                caster.stats.immunity_turns = effects.immunity_duration
                messages.append(f"🛡️ {caster.name} tạo tường gai! Miễn nhiễm {effects.immunity_duration} turns")
        
        # Attack skills
        elif skill.target_type in [SkillTarget.SINGLE_ENEMY, SkillTarget.ALL_ENEMIES, SkillTarget.AOE_SWEEP]:
            base_damage = caster.stats.physical_attack
            
            # Apply attack multiplier
            base_damage = int(base_damage * caster.stats.attack_multiplier)
            
            for target in targets:
                if not target.is_alive():
                    continue
                
                for hit in range(effects.hits):
                    damage = int(base_damage * effects.damage_multiplier)
                    
                    # Apply Strength rune bonus (skill damage increase)
                    if caster.character_stats and hasattr(caster.character_stats, 'skill_damage_bonus_percent'):
                        damage = int(damage * (1.0 + caster.character_stats.skill_damage_bonus_percent))
                    
                    # RNG variance: 90%-110%
                    damage = int(damage * random.uniform(0.9, 1.1))
                    
                    # Apply focus (x2 first hit only)
                    if caster.stats.focus_active and hit == 0:
                        damage *= 2
                        caster.stats.focus_active = False
                        messages.append(f"🎯 Focus kích hoạt! x2 damage")
                    
                    # Crit Tiers
                    # Chance can exceed 100% to roll higher tiers as per spec.
                    weapon_crit_chance = 0.1  # as ratio; 0.1 == 10%
                    weapon_crit_damage = 1.5  # base crit damage (after rune bonuses if applied to weapon stats)
                    if caster.weapon_stats:
                        weapon_crit_chance = caster.weapon_stats.crit_chance
                        weapon_crit_damage = caster.weapon_stats.crit_damage

                    # Determine crit tier
                    guaranteed_tier = 1 if effects.crit_guaranteed else 0
                    base_tiers = int(max(0.0, weapon_crit_chance))  # guaranteed tiers from full 100% chunks
                    frac = max(0.0, weapon_crit_chance - base_tiers)  # chance to upgrade one more tier
                    tier = max(base_tiers, guaranteed_tier)
                    if frac > 0 and random.random() < frac:
                        tier += 1

                    if tier > 0:
                        # Crit tier damage = 1 + tier * (crit_damage - 1)
                        crit_multiplier = 1.0 + tier * (weapon_crit_damage - 1.0)
                        damage = int(damage * crit_multiplier)
                        messages.append(f"💥 CHÍ MẠNG Tier {tier}!")
                    
                    # Deal damage
                    actual_dmg, dodged, dmg_msg = target.take_damage(damage, caster.combatant_id)
                    messages.extend(dmg_msg)
                    
                    # Counter damage (parry)
                    if target.stats.parry_active and not dodged and actual_dmg > 0:
                        counter = int(base_damage * 0.4)
                        counter_dmg, _, counter_msg = caster.take_damage(counter, target.combatant_id)
                        messages.append(f"⚔️ {target.name} phản đòn {counter_dmg} sát thương!")
                        messages.extend(counter_msg)
                    
                    # Status effects - use weapon status_chance if available
                    weapon_status_chance = effects.status_chance  # Default from skill
                    if caster.weapon_stats and hasattr(caster.weapon_stats, 'status_chance'):
                        weapon_status_chance = caster.weapon_stats.status_chance
                    
                    if effects.status_effect and random.random() < weapon_status_chance:
                        status = StatusEffect(
                            effect_type=effects.status_effect,
                            duration=3,
                            value=damage * 0.2,  # DoT = 20% weapon damage
                            source_id=caster.combatant_id
                        )
                        msg = target.add_status_effect(status)
                        messages.extend(msg)
        
        # Healing skills
        elif skill.target_type in [SkillTarget.SINGLE_ALLY, SkillTarget.ALL_ALLIES]:
            for target in targets:
                if effects.heal_percent > 0:
                    heal = int(target.stats.max_hp * effects.heal_percent)

                    # Healing can crit using weapon crit chance, fixed x1.5 multiplier (no tiers)
                    weapon_crit_chance = 0.0
                    if caster.weapon_stats and hasattr(caster.weapon_stats, 'crit_chance'):
                        weapon_crit_chance = max(0.0, caster.weapon_stats.crit_chance)
                    if random.random() < min(1.0, weapon_crit_chance):
                        heal = int(heal * 1.5)
                        messages.append("💖 CHÍ MẠNG hồi máu! x1.5")

                    _, msg = target.heal(heal)
                    messages.extend(msg)
                
                # Cleanse
                if effects.cleanse:
                    target.stats.status_effects.clear()
                    messages.append(f"✨ {target.name} được thanh tẩy!")
        
        # Taunt (all enemies)
        if effects.taunt:
            for target in targets:
                taunt_effect = StatusEffect(
                    effect_type="taunt",
                    duration=effects.taunt_duration,
                    source_id=caster.combatant_id
                )
                msg = target.add_status_effect(taunt_effect)
                messages.extend(msg)
        
        return messages
    
    def execute_basic_attack(self, attacker: Combatant, target: Combatant) -> List[str]:
        """
        Thực hiện đòn đánh thường (Fight)
        
        Returns:
            List of messages
        """
        messages = []
        
        messages.append(f"⚔️ {attacker.name} tấn công {target.name}!")
        
        # Use weapon attack if available, otherwise use physical_attack
        if attacker.weapon_stats:
            base_damage = attacker.weapon_stats.attack
        else:
            base_damage = attacker.stats.physical_attack
        base_damage = int(base_damage * attacker.stats.attack_multiplier)
        damage = int(base_damage * 0.5)  # Fight = 50% damage
        
        # RNG variance: 90%-110%
        damage = int(damage * random.uniform(0.9, 1.1))

        # Crit tiers (applies to basic attacks)
        weapon_crit_chance = 0.1  # default 10%
        weapon_crit_damage = 1.5  # default x1.5
        if attacker.weapon_stats:
            weapon_crit_chance = attacker.weapon_stats.crit_chance
            weapon_crit_damage = attacker.weapon_stats.crit_damage

        base_tiers = int(max(0.0, weapon_crit_chance))
        frac = max(0.0, weapon_crit_chance - base_tiers)
        tier = base_tiers
        if frac > 0 and random.random() < frac:
            tier += 1

        if tier > 0:
            crit_multiplier = 1.0 + tier * (weapon_crit_damage - 1.0)
            damage = int(damage * crit_multiplier)
            messages.append(f"💥 CHÍ MẠNG Tier {tier}!")

        actual_dmg, dodged, dmg_msg = target.take_damage(damage, attacker.combatant_id)
        messages.extend(dmg_msg)
        
        # Counter damage (parry)
        if target.stats.parry_active and not dodged and actual_dmg > 0:
            counter = int(base_damage * 0.4)
            counter_dmg, _, counter_msg = attacker.take_damage(counter, target.combatant_id)
            messages.append(f"⚔️ {target.name} phản đòn {counter_dmg} sát thương!")
            messages.extend(counter_msg)
        
        return messages
    
    def display_combat_status(self):
        """Hiển thị trạng thái combat"""
        print("\n" + "=" * 80)
        print(f"⚔️ TURN {self.turn} ⚔️")
        print("=" * 80)
        
        print("\n👥 PLAYER PARTY:")
        for i, combatant in enumerate(self.player_party):
            if combatant.is_alive():
                hp_bar = self._get_hp_bar(combatant.stats.current_hp, combatant.stats.max_hp)
                mp_bar = self._get_mp_bar(combatant.stats.current_mana, combatant.stats.max_mana)
                shield_str = f" [🛡️{combatant.stats.temporary_shield}]" if combatant.stats.temporary_shield > 0 else ""
                print(f"  [{i+1}] {combatant.name}")
                print(f"      HP: {hp_bar} {combatant.stats.current_hp}/{combatant.stats.max_hp}{shield_str}")
                print(f"      MP: {mp_bar} {combatant.stats.current_mana}/{combatant.stats.max_mana}")
                
                # Status effects
                if combatant.stats.status_effects:
                    effects_str = ", ".join([e.effect_type for e in combatant.stats.status_effects])
                    print(f"      Status: {effects_str}")
            else:
                print(f"  [{i+1}] {combatant.name} ☠️ DEAD")
        
        print("\n👹 ENEMY PARTY:")
        for i, combatant in enumerate(self.enemy_party):
            if combatant.is_alive():
                hp_bar = self._get_hp_bar(combatant.stats.current_hp, combatant.stats.max_hp)
                shield_str = f" [🛡️{combatant.stats.temporary_shield}]" if combatant.stats.temporary_shield > 0 else ""
                print(f"  [{i+1}] {combatant.name}")
                print(f"      HP: {hp_bar} {combatant.stats.current_hp}/{combatant.stats.max_hp}{shield_str}")
                
                if combatant.stats.status_effects:
                    effects_str = ", ".join([e.effect_type for e in combatant.stats.status_effects])
                    print(f"      Status: {effects_str}")
            else:
                print(f"  [{i+1}] {combatant.name} ☠️ DEAD")
        
        print("=" * 80)
    
    def _get_hp_bar(self, current: int, maximum: int, length: int = 20) -> str:
        """Tạo HP bar"""
        ratio = current / maximum if maximum > 0 else 0
        filled = int(ratio * length)
        bar = "█" * filled + "░" * (length - filled)
        return f"[{bar}]"
    
    def _get_mp_bar(self, current: int, maximum: int, length: int = 20) -> str:
        """Tạo MP bar"""
        ratio = current / maximum if maximum > 0 else 0
        filled = int(ratio * length)
        bar = "▓" * filled + "░" * (length - filled)
        return f"[{bar}]"


def create_simple_enemy(name: str, level: int, position: int = 0) -> Combatant:
    """Tạo enemy đơn giản"""
    base_hp = 100 + (level * 50)
    base_attack = 20 + (level * 10)
    base_defense = 10 + (level * 5)
    
    stats = CombatStats(
        max_hp=base_hp,
        current_hp=base_hp,
        max_mana=30,
        current_mana=30,
        physical_attack=base_attack,
        magic_attack=base_attack,
        defense=base_defense,
        temporary_shield=100,
        max_shield=100
    )
    
    return Combatant(
        combatant_id=f"enemy_{name}_{position}",
        name=name,
        is_player=False,
        stats=stats,
        position=position
    )
