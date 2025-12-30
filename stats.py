"""
RPG Game Stats System for Discord Bot
Hệ thống chỉ số nhân vật RPG
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

import random

# Reuse enums/tracker from weapon stats to keep resistance/effect alignment
from weapon_stats import (
    PhysicalEffect,
    ElementalEffect,
    ComboEffect,
    EffectTracker,
    WeaponStats,
    ResistanceProfile,
)


@dataclass
class ActiveEffectPayload:
    """Data needed to resolve per-turn DoT/debuff scaling."""

    effect: Enum
    primary_dmg: int = 0
    secondary_dmg: int = 0   # For dual-element combos
    turns_active: int = 0    # Increments each turn until effect expires

    def refresh(self, primary: int, secondary: int = 0):
        self.primary_dmg = primary
        self.secondary_dmg = secondary
        self.turns_active = 0

class DamageType(Enum):
    """Loại sát thương hiệu ứng vật lí"""
    SLASH = "chém"      # Chém
    IMPACT = "đập"      # Đập
    PIERCE = "đâm"      # Đâm


@dataclass
class CharacterStats:
    """
    Lớp quản lý các chỉ số nhân vật
    """
    # Base Stats
    hp: int = 100                          # Health Point - Máu cơ bản
    max_hp: int = 100                      # Max HP - Máu tối đa
    mp: int = 30                         # Mana Point - Mana cơ bản
    max_mp: int = 30                      # Max MP - Mana tối đa
    temporary_shield: int = 100              # Temporary Shield (TS) - Khiên tạm thời
    max_temporary_shield: int = 100         # Max TS - Giới hạn khiên tạm thời
    defense: int = 0                       # Defense - Chỉ số phòng thủ
    speed: int = 100                       # Speed - Chỉ số tốc độ
    
    # Resistance Stats - Kháng sát thương hiệu ứng
    resistance_slash: int = 0              # Kháng chém
    resistance_impact: int = 0             # Kháng đập
    resistance_pierce: int = 0             # Kháng đâm

    # Elemental resistances
    resistance_fire: int = 0
    resistance_poison: int = 0
    resistance_electric: int = 0
    resistance_frost: int = 0

    # Combo resistances
    resistance_toxic: int = 0
    resistance_radiation: int = 0
    resistance_blast: int = 0
    resistance_corrosive: int = 0
    resistance_frostbite: int = 0
    resistance_paralysis: int = 0

    # Effect tracker (3-turn decay by default)
    effects: EffectTracker = field(default_factory=EffectTracker)

    # RNG (configurable for deterministic tests)
    rng: random.Random = field(default_factory=random.Random)

    # Lưu damage nền cho DoT/debuff theo từng hiệu ứng
    active_effects: Dict[str, ActiveEffectPayload] = field(default_factory=dict)
    
    # Progression system (sẽ được set từ CharacterProgression)
    progression: Optional['CharacterProgression'] = None  # Tới import sau
    
    # Currency wallet
    wallet: Optional['CurrencyWallet'] = None  # Tới import sau

    # Race & Faction (sẽ được set từ CharacterRace)
    race: Optional['CharacterRace'] = None  # Tới import sau
    
    # Class system (CharacterClassState)
    char_class: Optional['CharacterClassState'] = None
    
    # Status flags
    is_alive: bool = True                  # Trạng thái sống/chết

    def __post_init__(self):
        """Khởi tạo các giá trị ban đầu"""
        self.max_hp = self.hp
        self.max_mp = self.mp
        # Khởi tạo wallet nếu chưa có
        if self.wallet is None:
            try:
                from currencies import CurrencyWallet
                self.wallet = CurrencyWallet()
            except Exception:
                self.wallet = None
        # Khởi tạo class nếu chưa có
        if self.char_class is None:
            try:
                from classes import CharacterClassState
                self.char_class = CharacterClassState()
            except Exception:
                self.char_class = None

    # ------------------------------------------------------------------
    # Helper: build resistance profile for weapon calculations
    # ------------------------------------------------------------------
    def to_resistance_profile(self) -> ResistanceProfile:
        # Combo resistances được tính bằng tổng của 2 hiệu ứng cơ bản
        toxic_res = self.resistance_fire + self.resistance_poison      # Fire + Poison
        radiation_res = self.resistance_fire + self.resistance_electric # Fire + Electric
        blast_res = self.resistance_fire + self.resistance_frost        # Fire + Frost
        corrosive_res = self.resistance_poison + self.resistance_electric # Poison + Electric
        frostbite_res = self.resistance_poison + self.resistance_frost  # Poison + Frost
        paralysis_res = self.resistance_electric + self.resistance_frost # Electric + Frost

        return ResistanceProfile(
            slash=self.resistance_slash,
            impact=self.resistance_impact,
            pierce=self.resistance_pierce,
            fire=self.resistance_fire,
            poison=self.resistance_poison,
            electric=self.resistance_electric,
            frost=self.resistance_frost,
            toxic=toxic_res,
            radiation=radiation_res,
            blast=blast_res,
            corrosive=corrosive_res,
            frostbite=frostbite_res,
            paralysis=paralysis_res,
        )

    def get_defense_reduction(self, incoming_attack: int) -> float:
        """
        Tính phần trăm giảm sát thương dựa trên DEF vs ATK
        
        Công thức:
        - defense_ratio = defense / incoming_attack
        - nếu ratio <= 0: giảm 0%
        - nếu ratio > 0: giảm = ratio * 50%
        - giảm tối đa: 95%
        
        Args:
            incoming_attack: Chỉ số tấn công đến
            
        Returns:
            float: Phần trăm giảm sát thương (0.0 - 0.95)
        """
        if incoming_attack <= 0:
            return 0.0
        
        defense_ratio = min(self.defense / incoming_attack, 2.0)  # Max ratio = 2.0
        damage_reduction = defense_ratio * 0.5  # Tối đa 100% * 0.5 = 50% at ratio 1
        
        # Giới hạn tối đa là 95%
        return min(damage_reduction, 0.95)

    def get_resistance_reduction(self, damage_type: DamageType) -> float:
        """
        Tính phần trăm giảm sát thương hiệu ứng dựa trên RES
        
        Công thức:
        - resistance_ratio = resistance / 100
        - giảm = resistance_ratio * 25%
        - giảm tối đa: 95%
        - cũng giảm khả năng dính hiệu ứng
        
        Args:
            damage_type: Loại sát thương
            
        Returns:
            float: Phần trăm giảm sát thương (0.0 - 0.95)
        """
        resistance_value = self.get_resistance_by_type(damage_type)
        resistance_ratio = resistance_value / 100.0
        damage_reduction = resistance_ratio * 0.25  # Tối đa 100/100 * 0.25 = 25% tại res=100
        
        return min(damage_reduction, 0.95)

    def get_resistance_by_type(self, damage_type) -> int:
        """
        Lấy giá trị kháng dựa trên loại sát thương/hiệu ứng.
        Hỗ trợ DamageType (cũ), PhysicalEffect, ElementalEffect, ComboEffect.
        """
        if damage_type in (DamageType.SLASH, PhysicalEffect.SLASH):
            return self.resistance_slash
        if damage_type in (DamageType.IMPACT, PhysicalEffect.IMPACT):
            return self.resistance_impact
        if damage_type in (DamageType.PIERCE, PhysicalEffect.PIERCE):
            return self.resistance_pierce

        if damage_type == ElementalEffect.FIRE:
            return self.resistance_fire
        if damage_type == ElementalEffect.POISON:
            return self.resistance_poison
        if damage_type == ElementalEffect.ELECTRIC:
            return self.resistance_electric
        if damage_type == ElementalEffect.FROST:
            return self.resistance_frost

        # Combo: tính từ các hiệu ứng cơ bản
        if damage_type == ComboEffect.TOXIC:
            return self.resistance_fire + self.resistance_poison
        if damage_type == ComboEffect.RADIATION:
            return self.resistance_fire + self.resistance_electric
        if damage_type == ComboEffect.BLAST:
            return self.resistance_fire + self.resistance_frost
        if damage_type == ComboEffect.CORROSIVE:
            return self.resistance_poison + self.resistance_electric
        if damage_type == ComboEffect.FROSTBITE:
            return self.resistance_poison + self.resistance_frost
        if damage_type == ComboEffect.PARALYSIS:
            return self.resistance_electric + self.resistance_frost

        return 0

    def calculate_damage_taken(self, base_damage: int, incoming_attack: int, 
                              damage_type: DamageType) -> int:
        """
        Tính toán sát thương cuối cùng nhân vật nhận
        
        Args:
            base_damage: Sát thương cơ bản
            incoming_attack: Chỉ số tấn công đối phương
            damage_type: Loại sát thương hiệu ứng
            
        Returns:
            int: Sát thương cuối cùng nhân vật nhận
        """
        # Tính giảm sát thương từ DEF
        defense_reduction = self.get_defense_reduction(incoming_attack)
        
        # Tính giảm sát thương từ RES
        resistance_reduction = self.get_resistance_reduction(damage_type)
        
        # Tổng giảm sát thương (không vượt quá 95%)
        total_reduction = min(defense_reduction + resistance_reduction, 0.95)
        
        # Sát thương cuối cùng
        final_damage = int(base_damage * (1 - total_reduction))
        
        return max(final_damage, 1)  # Tối thiểu 1 sát thương

    def take_damage(self, damage: int, damage_type: DamageType = None) -> Dict:
        """
        Áp dụng sát thương cho nhân vật
        
        Ưu tiên: Temporary Shield -> HP
        
        Args:
            damage: Sát thương nhận
            damage_type: Loại sát thương (tùy chọn)
            
        Returns:
            dict: Thông tin sát thương
                - shield_damage: Sát thương trên khiên
                - hp_damage: Sát thương trên máu
                - current_hp: Máu hiện tại
                - current_shield: Khiên hiện tại
                - is_alive: Còn sống hay không
        """
        remaining_damage = damage
        shield_damage = 0
        hp_damage = 0
        
        # Sát thương tác dụng vào khiên trước
        if self.temporary_shield > 0:
            shield_damage = min(remaining_damage, self.temporary_shield)
            self.temporary_shield -= shield_damage
            remaining_damage -= shield_damage
        
        # Sát thương còn lại tác dụng vào HP
        if remaining_damage > 0:
            hp_damage = remaining_damage
            self.hp -= hp_damage
        
        # Kiểm tra trạng thái sống chết
        if self.hp <= 0:
            self.is_alive = False
            self.hp = 0
        
        return {
            "shield_damage": shield_damage,
            "hp_damage": hp_damage,
            "total_damage": damage,
            "current_hp": self.hp,
            "current_shield": self.temporary_shield,
            "is_alive": self.is_alive
        }

    def take_true_damage(self, damage: int) -> Dict:
        """Bỏ qua khiên, trừ thẳng vào HP (dùng cho độc/toxic bypass TS)."""
        self.hp -= damage
        if self.hp <= 0:
            self.is_alive = False
            self.hp = 0
        return {
            "shield_damage": 0,
            "hp_damage": damage,
            "total_damage": damage,
            "current_hp": self.hp,
            "current_shield": self.temporary_shield,
            "is_alive": self.is_alive
        }

    # ------------------------------------------------------------------
    # Hiệu ứng (stack 3 turn, nếu không refresh sẽ mất)
    # ------------------------------------------------------------------
    def apply_effect(self, effect, stacks: int = 1):
        """Gán stack cho hiệu ứng và reset bộ đếm 3 turn."""
        return self.effects.apply(effect, stacks)

    def tick_effects(self):
        """Qua 1 lượt: tăng bộ đếm, xóa hiệu ứng hết hạn (3 turn không được refresh)."""
        return self.effects.tick()

    def get_effect_stacks(self, effect) -> int:
        """Lấy số stack hiện tại của hiệu ứng."""
        return self.effects.get_stacks(effect)

    # ------------------------------------------------------------------
    # Resolve all active effects per turn (DoT, stun chances, etc.)
    # ------------------------------------------------------------------
    def resolve_effects_for_turn(self) -> Dict:
        """
        Tính sát thương/hiệu ứng đang tồn tại cho 1 lượt.
        - Tăng tuổi hiệu ứng (+1 turn) cho payload
        - Tính DoT theo stack hiện tại (đã chứa kháng trong công thức)
        - Áp dụng sát thương (poison/toxic bypass TS)
        - Sau cùng tick() để xóa hiệu ứng quá 3 turn không được refresh
        Returns: dict summary {total_damage, details: list}
        """
        total_damage = 0
        details = []

        # Age effects by 1 turn for scaling types (electric/radiation/paralysis)
        for payload in self.active_effects.values():
            payload.turns_active += 1

        def apply(dmg: float, bypass_ts: bool, label: str):
            nonlocal total_damage
            dmg_int = int(dmg)
            if dmg_int <= 0:
                return
            if bypass_ts:
                self.take_true_damage(dmg_int)
            else:
                self.take_damage(dmg_int)
            total_damage += dmg_int
            details.append({"effect": label, "damage": dmg_int, "bypass_ts": bypass_ts})

        # Iterate current active effects
        for key, payload in list(self.active_effects.items()):
            stacks = self.get_effect_stacks(payload.effect)
            if stacks <= 0:
                continue

            res_val = self.get_resistance_by_type(payload.effect)
            eff = payload.effect

            if eff == PhysicalEffect.SLASH:
                dmg = WeaponStats.slash_dot_per_turn(payload.primary_dmg, res_val, stacks)
                apply(dmg, False, key)
            elif eff == PhysicalEffect.IMPACT:
                # stun chance handled outside; no DoT
                continue
            elif eff == PhysicalEffect.PIERCE:
                # armor shred chance handled outside; no DoT
                continue
            elif eff == ElementalEffect.FIRE:
                dmg, atk_down = WeaponStats.fire_dot_per_turn(payload.primary_dmg, res_val, stacks)
                apply(dmg, False, key)
                details.append({"effect": key, "atk_down": atk_down})
            elif eff == ElementalEffect.POISON:
                dmg = WeaponStats.poison_dot_per_turn(payload.primary_dmg, res_val, stacks)
                apply(dmg, True, key)
            elif eff == ElementalEffect.ELECTRIC:
                dmg, stun_bonus = WeaponStats.electric_dot_per_turn(payload.primary_dmg, res_val, payload.turns_active, stacks)
                apply(dmg, False, key)
                details.append({"effect": key, "stun_bonus": stun_bonus})
            elif eff == ElementalEffect.FROST:
                slow, crit_vuln = WeaponStats.frost_slow_and_crit_vuln(stacks)
                details.append({"effect": key, "slow": slow, "crit_vuln": crit_vuln})

            elif eff == ComboEffect.TOXIC:
                dmg, atk_down, bypass = WeaponStats.toxic_dot_per_turn(payload.primary_dmg, payload.secondary_dmg, res_val, stacks)
                apply(dmg, bypass, key)
                details.append({"effect": key, "atk_down": atk_down})
            elif eff == ComboEffect.RADIATION:
                dmg, confuse_chance, reflected = WeaponStats.radiation_dot_and_confuse(payload.primary_dmg, payload.secondary_dmg, res_val, payload.turns_active, stacks)
                apply(dmg, False, key)
                details.append({"effect": key, "confuse_chance": confuse_chance, "reflect_ratio": reflected})
            elif eff == ComboEffect.BLAST:
                # Blast damage được xử lý ngay khi apply; không DoT lặp
                continue
            elif eff == ComboEffect.CORROSIVE:
                dmg, def_down = WeaponStats.corrosive_dot_and_def_down(payload.primary_dmg, payload.secondary_dmg, res_val, stacks)
                apply(dmg, False, key)
                details.append({"effect": key, "def_down": def_down})
            elif eff == ComboEffect.FROSTBITE:
                # Nổ đã xử lý khi đạt ngưỡng; không DoT lặp
                continue
            elif eff == ComboEffect.PARALYSIS:
                dmg, stun_bonus = WeaponStats.paralysis_dot_and_stun(payload.primary_dmg, payload.secondary_dmg, res_val, payload.turns_active, stacks)
                apply(dmg, False, key)
                details.append({"effect": key, "stun_bonus": stun_bonus})

        # Tick decay (3-turn rule). Remove payloads for expired effects.
        expired = self.tick_effects()
        for key in expired.keys():
            self.active_effects.pop(key, None)

        return {"total_damage": total_damage, "details": details, "expired": list(expired.keys())}

    # ------------------------------------------------------------------
    # Weapon hit -> apply stacks and store payload for DoT/debuff
    # ------------------------------------------------------------------
    def _upsert_payload(self, effect, primary: int, secondary: int = 0):
        key = effect.value if isinstance(effect, Enum) else str(effect)
        payload = self.active_effects.get(key)
        if payload is None:
            payload = ActiveEffectPayload(effect=effect)
            self.active_effects[key] = payload
        payload.refresh(primary, secondary)

    def _component_damage_for_effect(self, weapon: WeaponStats, effect) -> Tuple[int, int]:
        """Return (primary, secondary) damage components for an effect."""
        if effect == PhysicalEffect.SLASH:
            return weapon.slash, 0
        if effect == PhysicalEffect.IMPACT:
            return weapon.impact, 0
        if effect == PhysicalEffect.PIERCE:
            return weapon.pierce, 0

        if effect == ElementalEffect.FIRE:
            return weapon.fire, 0
        if effect == ElementalEffect.POISON:
            return weapon.poison, 0
        if effect == ElementalEffect.ELECTRIC:
            return weapon.electric, 0
        if effect == ElementalEffect.FROST:
            return weapon.frost, 0

        # Combo: prefer base components; fallback to effect total split half/half
        if effect == ComboEffect.TOXIC:
            a = weapon.fire if weapon.fire else weapon.toxic // 2
            b = weapon.poison if weapon.poison else weapon.toxic - a
            return a, b
        if effect == ComboEffect.RADIATION:
            a = weapon.fire if weapon.fire else weapon.radiation // 2
            b = weapon.electric if weapon.electric else weapon.radiation - a
            return a, b
        if effect == ComboEffect.BLAST:
            a = weapon.fire if weapon.fire else weapon.blast // 2
            b = weapon.frost if weapon.frost else weapon.blast - a
            return a, b
        if effect == ComboEffect.CORROSIVE:
            a = weapon.poison if weapon.poison else weapon.corrosive // 2
            b = weapon.electric if weapon.electric else weapon.corrosive - a
            return a, b
        if effect == ComboEffect.FROSTBITE:
            a = weapon.poison if weapon.poison else weapon.frostbite // 2
            b = weapon.frost if weapon.frost else weapon.frostbite - a
            return a, b
        if effect == ComboEffect.PARALYSIS:
            a = weapon.electric if weapon.electric else weapon.paralysis // 2
            b = weapon.frost if weapon.frost else weapon.paralysis - a
            return a, b
        return 0, 0

    def apply_hit_from_weapon(self, weapon: WeaponStats, rng: Optional[random.Random] = None) -> Dict:
        """Nhận một đòn đánh: tính stack hiệu ứng dựa trên res và lưu payload cho DoT."""
        rng = rng or self.rng
        resist = self.to_resistance_profile()
        report = weapon.build_application_report(resist)

        applied = {}

        def add_stacks(effect_enum, info: Dict):
            guaranteed = info.get("guaranteed_stacks", 0)
            extra_chance = info.get("extra_stack_chance", 0.0)
            stacks_to_add = guaranteed
            if extra_chance > 0 and rng.random() < extra_chance:
                stacks_to_add += 1
            if stacks_to_add <= 0:
                return 0
            self.apply_effect(effect_enum, stacks_to_add)
            primary, secondary = self._component_damage_for_effect(weapon, effect_enum)
            self._upsert_payload(effect_enum, primary, secondary)
            applied[effect_enum.value] = stacks_to_add
            return stacks_to_add

        # Physical
        if "slash" in report:
            add_stacks(PhysicalEffect.SLASH, report["slash"])
        if "impact" in report:
            add_stacks(PhysicalEffect.IMPACT, report["impact"])
        if "pierce" in report:
            add_stacks(PhysicalEffect.PIERCE, report["pierce"])

        # Elemental
        if "fire" in report:
            add_stacks(ElementalEffect.FIRE, report["fire"])
        if "poison" in report:
            add_stacks(ElementalEffect.POISON, report["poison"])
        if "electric" in report:
            add_stacks(ElementalEffect.ELECTRIC, report["electric"])
        if "frost" in report:
            add_stacks(ElementalEffect.FROST, report["frost"])

        # Combo
        if "toxic" in report:
            add_stacks(ComboEffect.TOXIC, report["toxic"])
        if "radiation" in report:
            add_stacks(ComboEffect.RADIATION, report["radiation"])
        if "blast" in report:
            # Blast gây nổ ngay lập tức theo stack hiện có sau khi add
            gained = add_stacks(ComboEffect.BLAST, report["blast"])
            if gained:
                stacks_now = self.get_effect_stacks(ComboEffect.BLAST)
                primary, secondary = self._component_damage_for_effect(weapon, ComboEffect.BLAST)
                res_val = self.get_resistance_by_type(ComboEffect.BLAST)
                explosion = WeaponStats.blast_explosion(primary, secondary, res_val, stacks_now)
                self.take_damage(int(explosion), damage_type=DamageType.IMPACT)
                applied["blast_explosion_damage"] = int(explosion)
        if "corrosive" in report:
            add_stacks(ComboEffect.CORROSIVE, report["corrosive"])
        if "frostbite" in report:
            gained = add_stacks(ComboEffect.FROSTBITE, report["frostbite"])
            if gained:
                stacks_now = self.get_effect_stacks(ComboEffect.FROSTBITE)
                primary, secondary = self._component_damage_for_effect(weapon, ComboEffect.FROSTBITE)
                res_val = self.get_resistance_by_type(ComboEffect.FROSTBITE)
                triggers = WeaponStats.frostbite_triggers(primary, secondary, res_val, stacks_now)
                if triggers:
                    applied["frostbite_triggers"] = triggers
                    # Áp dụng sát thương ngay khi đạt ngưỡng
                    for data in triggers.values():
                        dmg = int(data["damage"])
                        self.take_damage(dmg, damage_type=DamageType.IMPACT)
        if "paralysis" in report:
            add_stacks(ComboEffect.PARALYSIS, report["paralysis"])

        applied["crit"] = report.get("crit", {})
        applied["attack_speed"] = report.get("attack_speed", {})
        return applied

    def heal(self, amount: int) -> Dict:
        """
        Hồi máu cho nhân vật
        
        Args:
            amount: Lượng máu hồi
            
        Returns:
            dict: Thông tin hồi máu
        """
        old_hp = self.hp
        self.hp = min(self.hp + amount, self.max_hp)
        actual_heal = self.hp - old_hp
        
        return {
            "amount_healed": actual_heal,
            "current_hp": self.hp,
            "max_hp": self.max_hp
        }

    def restore_mana(self, amount: int) -> Dict:
        """
        Khôi phục Mana
        
        Args:
            amount: Lượng mana khôi phục
            
        Returns:
            dict: Thông tin khôi phục mana
        """
        old_mp = self.mp
        self.mp = min(self.mp + amount, self.max_mp)
        actual_restore = self.mp - old_mp
        
        return {
            "amount_restored": actual_restore,
            "current_mp": self.mp,
            "max_mp": self.max_mp
        }

    def add_shield(self, amount: int) -> Dict:
        """
        Thêm khiên tạm thời
        
        Args:
            amount: Lượng khiên thêm
            
        Returns:
            dict: Thông tin khiên
        """
        self.temporary_shield += amount
        
        return {
            "amount_added": amount,
            "current_shield": self.temporary_shield
        }

    def get_stat_info(self) -> str:
        """
        Lấy thông tin tất cả chỉ số dưới dạng chuỗi
        
        Returns:
            str: Thông tin chi tiết chỉ số
        """
        status = "⚠️ Chết" if not self.is_alive else "✅ Sống"
        
        info = f"""
╔═══════════════════════════════╗
║       THÔNG TIN NHÂN VẬT       ║
╚═══════════════════════════════╝

**Chỉ Số Cơ Bản:**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
❤️  HP (Máu):           {self.hp}/{self.max_hp}
💙 MP (Mana):           {self.mp}/{self.max_mp}
🛡️  Temporary Shield:   {self.temporary_shield}
📊 Status:              {status}

**Chỉ Số Phòng Thủ:**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚔️  Defense (Phòng Thủ): {self.defense}
🌪️  Speed (Tốc Độ):     {self.speed}

**Chỉ Số Kháng (Resistance):**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔪 Kháng Chém (Slash):   {self.resistance_slash}
👊 Kháng Đập (Impact):   {self.resistance_impact}
💥 Kháng Đâm (Pierce):   {self.resistance_pierce}
🔥 Kháng Lửa (Fire):     {self.resistance_fire}
☠️  Kháng Độc (Poison):  {self.resistance_poison}
⚡ Kháng Sét (Electric): {self.resistance_electric}
❄️  Kháng Băng (Frost):  {self.resistance_frost}
🧪 Kháng Toxic:          {self.resistance_fire + self.resistance_poison}
☢️  Kháng Radiation:     {self.resistance_fire + self.resistance_electric}
💣 Kháng Blast:          {self.resistance_fire + self.resistance_frost}
🧹 Kháng Corrosive:      {self.resistance_poison + self.resistance_electric}
🥶 Kháng Frostbite:      {self.resistance_poison + self.resistance_frost}
⛓️  Kháng Paralysis:     {self.resistance_electric + self.resistance_frost}
"""
        return info

    def __str__(self) -> str:
        """Hiển thị thông tin nhân vật"""
        return self.get_stat_info()


# Ví dụ sử dụng
if __name__ == "__main__":
    # Demo nhân vật + đòn đánh từ weapon
    player = CharacterStats(
        hp=120,
        mp=90,
        defense=50,
        resistance_slash=30,
        resistance_impact=20,
        resistance_pierce=40,
        resistance_fire=20,
        resistance_poison=10,
        resistance_electric=15,
    )

    weapon = WeaponStats(
        attack=120,
        slash=60,
        impact=10,
        pierce=10,
        fire=30,
        poison=25,
        electric=20,
        frost=0,
        toxic=0,
        attack_speed=1.0,
        crit_chance=0.25,
        crit_damage=1.8,
        status_chance=1.0,
    )

    print("Trước đòn đánh:")
    print(player)

    applied = player.apply_hit_from_weapon(weapon)
    print("\nStacks sau đòn đánh:", applied)

    # Giả lập 4 lượt để thấy decay 3 turn
    for turn in range(1, 5):
        result = player.resolve_effects_for_turn()
        print(f"\nLượt {turn}: damage={result['total_damage']} details={result['details']} expired={result['expired']}")
        print(f"HP hiện tại: {player.hp}, Shield: {player.temporary_shield}")
