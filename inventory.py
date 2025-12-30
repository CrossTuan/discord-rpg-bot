from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class ItemCategory(Enum):
    """9 hạng mục trong túi đồ"""
    WEAPON = "Vũ khí"
    CORE = "Core"
    RUNE = "Runes"
    ARMOR = "Giáp"
    CONSUMABLE = "Potion và món ăn"
    MATERIAL = "Nguyên liệu"
    ORE = "Quặng"
    WOOD = "Gỗ"
    CURRENCY = "Tiền tệ"


class MaterialType(Enum):
    """Các loại nguyên liệu"""
    LEATHER = "Da"
    CLOTH = "Vải"
    MEAT = "Thịt"
    FISH = "Cá"
    HERB = "Thảo dược"


class ArmorType(Enum):
    """Các loại giáp"""
    HELMET = "Mũ"
    CHEST = "Thân"
    GLOVES = "Tay"
    BOOTS = "Chân"


class PotionType(Enum):
    """Các loại potion"""
    HEALTH = "Hồi máu"
    MANA = "Hồi mana"
    STAMINA = "Hồi stamina"
    BUFF = "Tăng sức mạnh"
    ANTIDOTE = "Giải độc"
    ELIXIR = "Elixir đặc biệt"


class FoodType(Enum):
    """Các loại món ăn"""
    MEAL = "Bữa ăn"
    SNACK = "Đồ ăn vặt"
    DRINK = "Đồ uống"
    DESSERT = "Tráng miệng"
    FEAST = "Tiệc buffet"


class RuneType(Enum):
    """Loại rune"""
    WEAPON_UPGRADE = "Nâng cấp vũ khí"
    CORE_UPGRADE = "Nâng cấp Core"
    STAT_BOOST = "Tăng chỉ số"


@dataclass
class InventoryItem:
    """Item cơ bản trong túi đồ"""
    name: str
    quantity: int
    category: ItemCategory
    description: str = ""
    
    def __str__(self):
        return f"{self.name} x{self.quantity}"


@dataclass
class WeaponItem(InventoryItem):
    """Vũ khí trong túi đồ"""
    weapon_type: str = ""  # Sword, Bow, Staff, etc.
    rarity: str = "Common"
    level: int = 1
    attack: int = 0
    
    def __post_init__(self):
        self.category = ItemCategory.WEAPON
    
    def __str__(self):
        return f"{self.name} +{self.level} ({self.rarity}) - ATK: {self.attack}"


@dataclass
class CoreItem(InventoryItem):
    """Core trong túi đồ"""
    core_type: str = ""  # Fire, Ice, Lightning, etc.
    rarity: str = "Common"
    level: int = 1
    bonus_stats: Dict[str, int] = field(default_factory=dict)
    
    def __post_init__(self):
        self.category = ItemCategory.CORE
    
    def __str__(self):
        stats = ", ".join([f"{k}+{v}" for k, v in self.bonus_stats.items()])
        return f"{self.name} +{self.level} ({self.rarity}) - {stats}"


@dataclass
class RuneItem(InventoryItem):
    """Rune dùng để nâng cấp"""
    rune_type: RuneType = RuneType.WEAPON_UPGRADE
    tier: int = 1  # Tier rune (1-5)
    
    def __post_init__(self):
        self.category = ItemCategory.RUNE
    
    def __str__(self):
        return f"{self.name} (Tier {self.tier}) x{self.quantity}"


@dataclass
class ArmorItem(InventoryItem):
    """Giáp trong túi đồ"""
    armor_type: ArmorType = ArmorType.CHEST
    rarity: str = "Common"
    level: int = 1
    defense: int = 0
    
    def __post_init__(self):
        self.category = ItemCategory.ARMOR
    
    def __str__(self):
        return f"{self.name} +{self.level} ({self.rarity}) [{self.armor_type.value}] - DEF: {self.defense}"


@dataclass
class PotionItem(InventoryItem):
    """Potion trong túi đồ"""
    potion_type: PotionType = PotionType.HEALTH
    effect_value: int = 0  # Lượng hồi phục/buff
    duration: int = 0  # Thời gian hiệu ứng (giây), 0 = instant
    cooldown: int = 0  # Cooldown giữa các lần dùng (giây)
    
    def __post_init__(self):
        self.category = ItemCategory.CONSUMABLE
    
    def __str__(self):
        if self.duration > 0:
            return f"{self.name} [{self.potion_type.value}] (+{self.effect_value} trong {self.duration}s) x{self.quantity}"
        else:
            return f"{self.name} [{self.potion_type.value}] (+{self.effect_value}) x{self.quantity}"


@dataclass
class FoodItem(InventoryItem):
    """Món ăn trong túi đồ"""
    food_type: FoodType = FoodType.MEAL
    health_restore: int = 0  # Hồi máu
    mana_restore: int = 0  # Hồi mana
    buff_stats: Dict[str, int] = field(default_factory=dict)  # Buff tạm thời
    buff_duration: int = 0  # Thời gian buff (giây)
    
    def __post_init__(self):
        self.category = ItemCategory.CONSUMABLE
    
    def __str__(self):
        effects = []
        if self.health_restore > 0:
            effects.append(f"HP+{self.health_restore}")
        if self.mana_restore > 0:
            effects.append(f"MP+{self.mana_restore}")
        if self.buff_stats:
            buff_str = ", ".join([f"{k}+{v}" for k, v in self.buff_stats.items()])
            effects.append(f"{buff_str} ({self.buff_duration}s)")
        
        effect_str = ", ".join(effects) if effects else "No effect"
        return f"{self.name} [{self.food_type.value}] ({effect_str}) x{self.quantity}"


@dataclass
class MaterialItem(InventoryItem):
    """Nguyên liệu (da, vải, thịt, cá, thảo dược)"""
    material_type: MaterialType = MaterialType.LEATHER
    grade: str = "Normal"  # Normal, Fine, Superior
    source: str = ""  # Monster, Fishing, Exploration, Chest
    
    def __post_init__(self):
        self.category = ItemCategory.MATERIAL
    
    def __str__(self):
        return f"{self.name} ({self.grade}) x{self.quantity}"


@dataclass
class OreItem(InventoryItem):
    """Quặng từ đào đá"""
    ore_type: str = ""  # Iron, Copper, Gold, Mithril, etc.
    grade: str = "Normal"  # Normal, Fine, Superior
    source: str = ""  # Mining, Chest
    
    def __post_init__(self):
        self.category = ItemCategory.ORE
    
    def __str__(self):
        return f"{self.name} ({self.grade}) x{self.quantity}"


@dataclass
class WoodItem(InventoryItem):
    """Gỗ từ chặt cây"""
    wood_type: str = ""  # Oak, Pine, Maple, Elder, etc.
    grade: str = "Normal"  # Normal, Fine, Superior
    source: str = ""  # Logging, Chest
    
    def __post_init__(self):
        self.category = ItemCategory.WOOD
    
    def __str__(self):
        return f"{self.name} ({self.grade}) x{self.quantity}"


@dataclass
class Inventory:
    """Túi đồ với 9 hạng mục"""
    # Mỗi category lưu dict với key là item_id, value là item
    weapons: Dict[str, WeaponItem] = field(default_factory=dict)
    cores: Dict[str, CoreItem] = field(default_factory=dict)
    runes: Dict[str, RuneItem] = field(default_factory=dict)
    armors: Dict[str, ArmorItem] = field(default_factory=dict)
    consumables: Dict[str, 'InventoryItem'] = field(default_factory=dict)  # Potions + Foods
    materials: Dict[str, MaterialItem] = field(default_factory=dict)
    ores: Dict[str, OreItem] = field(default_factory=dict)
    woods: Dict[str, WoodItem] = field(default_factory=dict)
    
    # Currency được quản lý bởi CurrencyWallet (không lưu ở đây)
    # Chỉ reference đến wallet
    currency_wallet = None  # Will be set from currencies.py
    
    # Giới hạn số lượng mỗi loại (optional)
    max_weapons: int = 50
    max_cores: int = 50
    max_runes: int = 999
    max_armors: int = 50
    max_consumables: int = 999
    max_materials: int = 999
    max_ores: int = 999
    max_woods: int = 999
    
    def _get_category_storage(self, category: ItemCategory) -> Dict:
        """Lấy storage dict theo category"""
        category_map = {
            ItemCategory.WEAPON: self.weapons,
            ItemCategory.CORE: self.cores,
            ItemCategory.RUNE: self.runes,
            ItemCategory.ARMOR: self.armors,
            ItemCategory.CONSUMABLE: self.consumables,
            ItemCategory.MATERIAL: self.materials,
            ItemCategory.ORE: self.ores,
            ItemCategory.WOOD: self.woods,
        }
        return category_map.get(category, {})
    
    def _get_category_limit(self, category: ItemCategory) -> int:
        """Lấy giới hạn theo category"""
        limit_map = {
            ItemCategory.WEAPON: self.max_weapons,
            ItemCategory.CORE: self.max_cores,
            ItemCategory.RUNE: self.max_runes,
            ItemCategory.ARMOR: self.max_armors,
            ItemCategory.CONSUMABLE: self.max_consumables,
            ItemCategory.MATERIAL: self.max_materials,
            ItemCategory.ORE: self.max_ores,
            ItemCategory.WOOD: self.max_woods,
        }
        return limit_map.get(category, 999)
    
    def _generate_item_id(self, item: InventoryItem) -> str:
        """Tạo unique ID cho item"""
        # Với stackable items (runes, consumables, materials, ores, woods): stack theo name
        if item.category in [ItemCategory.RUNE, ItemCategory.CONSUMABLE, ItemCategory.MATERIAL, ItemCategory.ORE, ItemCategory.WOOD]:
            if isinstance(item, RuneItem):
                return f"{item.name}_tier{item.tier}"
            elif isinstance(item, (PotionItem, FoodItem)):
                return f"{item.name}"  # Potions và foods stack theo tên
            elif isinstance(item, MaterialItem):
                return f"{item.name}_{item.grade}"
            elif isinstance(item, OreItem):
                return f"{item.name}_{item.grade}"
            elif isinstance(item, WoodItem):
                return f"{item.name}_{item.grade}"
        
        # Với equipment (weapons, cores, armors): mỗi item riêng biệt
        import uuid
        return f"{item.name}_{uuid.uuid4().hex[:8]}"
    
    def add_item(self, item: InventoryItem) -> Dict:
        """
        Thêm item vào túi đồ
        
        Returns:
            Dict với keys: success, message, item_id
        """
        if item.category == ItemCategory.CURRENCY:
            return {
                "success": False,
                "message": "Currency được quản lý bởi CurrencyWallet, không qua inventory",
                "item_id": None
            }
        
        storage = self._get_category_storage(item.category)
        limit = self._get_category_limit(item.category)
        
        # Check limit cho equipment categories
        if item.category in [ItemCategory.WEAPON, ItemCategory.CORE, ItemCategory.ARMOR]:
            if len(storage) >= limit:
                return {
                    "success": False,
                    "message": f"Túi {item.category.value} đã đầy! (Tối đa: {limit})",
                    "item_id": None
                }
        
        item_id = self._generate_item_id(item)
        
        # Stack với items có cùng ID (runes, materials, ores, woods)
        if item_id in storage:
            storage[item_id].quantity += item.quantity
            return {
                "success": True,
                "message": f"Đã thêm {item.quantity}x {item.name} (Total: {storage[item_id].quantity})",
                "item_id": item_id
            }
        
        # Thêm item mới
        storage[item_id] = item
        return {
            "success": True,
            "message": f"Đã nhận {item.quantity}x {item.name}",
            "item_id": item_id
        }
    
    def remove_item(self, category: ItemCategory, item_id: str, quantity: int = 1) -> Dict:
        """
        Xóa/giảm số lượng item
        
        Returns:
            Dict với keys: success, message, removed_item
        """
        storage = self._get_category_storage(category)
        
        if item_id not in storage:
            return {
                "success": False,
                "message": "Item không tồn tại trong túi đồ",
                "removed_item": None
            }
        
        item = storage[item_id]
        
        # Check quantity
        if quantity > item.quantity:
            return {
                "success": False,
                "message": f"Không đủ {item.name}! (Có: {item.quantity}, cần: {quantity})",
                "removed_item": None
            }
        
        # Giảm quantity hoặc xóa item
        item.quantity -= quantity
        removed_item = item
        
        if item.quantity <= 0:
            del storage[item_id]
            message = f"Đã sử dụng hết {item.name}"
        else:
            message = f"Đã dùng {quantity}x {item.name} (Còn: {item.quantity})"
        
        return {
            "success": True,
            "message": message,
            "removed_item": removed_item
        }
    
    def get_item(self, category: ItemCategory, item_id: str) -> Optional[InventoryItem]:
        """Lấy item theo ID"""
        storage = self._get_category_storage(category)
        return storage.get(item_id)
    
    def get_category_items(self, category: ItemCategory) -> List[InventoryItem]:
        """Lấy tất cả items trong một category"""
        storage = self._get_category_storage(category)
        return list(storage.values())
    
    def get_total_count(self, category: ItemCategory) -> int:
        """Đếm tổng số unique items trong category"""
        storage = self._get_category_storage(category)
        return len(storage)
    
    def search_items(self, keyword: str) -> Dict[ItemCategory, List[InventoryItem]]:
        """Tìm items theo tên"""
        results = {}
        
        for category in ItemCategory:
            if category == ItemCategory.CURRENCY:
                continue
            
            storage = self._get_category_storage(category)
            matches = [item for item in storage.values() if keyword.lower() in item.name.lower()]
            
            if matches:
                results[category] = matches
        
        return results
    
    def display_inventory(self, category: Optional[ItemCategory] = None) -> str:
        """
        Hiển thị túi đồ
        
        Args:
            category: Nếu None, hiển thị tất cả. Nếu có category, chỉ hiển thị category đó
        """
        lines = ["=" * 60, "📦 TÚI ĐỒ", "=" * 60]
        
        categories_to_display = [category] if category else [
            ItemCategory.WEAPON,
            ItemCategory.CORE,
            ItemCategory.RUNE,
            ItemCategory.ARMOR,
            ItemCategory.CONSUMABLE,
            ItemCategory.MATERIAL,
            ItemCategory.ORE,
            ItemCategory.WOOD,
            ItemCategory.CURRENCY
        ]
        
        for cat in categories_to_display:
            lines.append(f"\n【{cat.value}】")
            
            if cat == ItemCategory.CURRENCY:
                # Display currency from wallet
                if self.currency_wallet:
                    lines.append(f"  💰 Gold: {self.currency_wallet.gold}")
                    lines.append(f"  💎 Magic Stone: {self.currency_wallet.magic_stone}")
                else:
                    lines.append("  (Chưa có ví tiền)")
                continue
            
            storage = self._get_category_storage(cat)
            
            if not storage:
                lines.append("  (Trống)")
                continue
            
            # Hiển thị items
            limit = self._get_category_limit(cat)
            count = len(storage)
            
            if cat in [ItemCategory.WEAPON, ItemCategory.CORE, ItemCategory.ARMOR]:
                lines.append(f"  ({count}/{limit})")
            
            for item_id, item in storage.items():
                lines.append(f"  • {item}")
        
        lines.append("=" * 60)
        return "\n".join(lines)
    
    def get_summary(self) -> str:
        """Tóm tắt túi đồ"""
        summary = [
            "📦 Túi đồ:",
            f"  Vũ khí: {len(self.weapons)}/{self.max_weapons}",
            f"  Core: {len(self.cores)}/{self.max_cores}",
            f"  Runes: {sum(r.quantity for r in self.runes.values())} items",
            f"  Giáp: {len(self.armors)}/{self.max_armors}",
            f"  Potion & Món ăn: {sum(c.quantity for c in self.consumables.values())} items",
            f"  Nguyên liệu: {sum(m.quantity for m in self.materials.values())} items",
            f"  Quặng: {sum(o.quantity for o in self.ores.values())} items",
            f"  Gỗ: {sum(w.quantity for w in self.woods.values())} items",
        ]
        
        if self.currency_wallet:
            summary.append(f"  Gold: {self.currency_wallet.gold}")
            summary.append(f"  Magic Stone: {self.currency_wallet.magic_stone}")
        
        return "\n".join(summary)


# ===== HELPER FUNCTIONS =====

def create_weapon_item(name: str, weapon_type: str, rarity: str, level: int, attack: int, 
                       quantity: int = 1, description: str = "") -> WeaponItem:
    """Tạo vũ khí"""
    return WeaponItem(
        name=name,
        quantity=quantity,
        weapon_type=weapon_type,
        rarity=rarity,
        level=level,
        attack=attack,
        description=description,
        category=ItemCategory.WEAPON
    )


def create_core_item(name: str, core_type: str, rarity: str, level: int,
                     bonus_stats: Dict[str, int], quantity: int = 1, description: str = "") -> CoreItem:
    """Tạo core"""
    return CoreItem(
        name=name,
        quantity=quantity,
        core_type=core_type,
        rarity=rarity,
        level=level,
        bonus_stats=bonus_stats,
        description=description,
        category=ItemCategory.CORE
    )


def create_rune_item(name: str, rune_type: RuneType, tier: int, quantity: int = 1,
                     description: str = "") -> RuneItem:
    """Tạo rune"""
    return RuneItem(
        name=name,
        quantity=quantity,
        rune_type=rune_type,
        tier=tier,
        description=description,
        category=ItemCategory.RUNE
    )


def create_armor_item(name: str, armor_type: ArmorType, rarity: str, level: int,
                      defense: int, quantity: int = 1, description: str = "") -> ArmorItem:
    """Tạo giáp"""
    return ArmorItem(
        name=name,
        quantity=quantity,
        armor_type=armor_type,
        rarity=rarity,
        level=level,
        defense=defense,
        description=description,
        category=ItemCategory.ARMOR
    )


def create_material_item(name: str, material_type: MaterialType, grade: str,
                         source: str, quantity: int = 1, description: str = "") -> MaterialItem:
    """Tạo nguyên liệu"""
    return MaterialItem(
        name=name,
        quantity=quantity,
        material_type=material_type,
        grade=grade,
        source=source,
        description=description,
        category=ItemCategory.MATERIAL
    )


def create_ore_item(name: str, ore_type: str, grade: str, source: str,
                    quantity: int = 1, description: str = "") -> OreItem:
    """Tạo quặng"""
    return OreItem(
        name=name,
        quantity=quantity,
        ore_type=ore_type,
        grade=grade,
        source=source,
        description=description,
        category=ItemCategory.ORE
    )


def create_wood_item(name: str, wood_type: str, grade: str, source: str,
                     quantity: int = 1, description: str = "") -> WoodItem:
    """Tạo gỗ"""
    return WoodItem(
        name=name,
        quantity=quantity,
        wood_type=wood_type,
        grade=grade,
        source=source,
        description=description,
        category=ItemCategory.WOOD
    )


def create_potion_item(name: str, potion_type: PotionType, effect_value: int,
                       duration: int = 0, cooldown: int = 0, quantity: int = 1,
                       description: str = "") -> PotionItem:
    """Tạo potion"""
    return PotionItem(
        name=name,
        quantity=quantity,
        potion_type=potion_type,
        effect_value=effect_value,
        duration=duration,
        cooldown=cooldown,
        description=description,
        category=ItemCategory.CONSUMABLE
    )


def create_food_item(name: str, food_type: FoodType, health_restore: int = 0,
                     mana_restore: int = 0, buff_stats: Dict[str, int] = None,
                     buff_duration: int = 0, quantity: int = 1,
                     description: str = "") -> FoodItem:
    """Tạo món ăn"""
    if buff_stats is None:
        buff_stats = {}
    
    return FoodItem(
        name=name,
        quantity=quantity,
        food_type=food_type,
        health_restore=health_restore,
        mana_restore=mana_restore,
        buff_stats=buff_stats,
        buff_duration=buff_duration,
        description=description,
        category=ItemCategory.CONSUMABLE
    )
