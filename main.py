import discord
from discord.ext import commands
from discord import app_commands
from discord.ui import Button, View, Select
import os
import json
from typing import Optional
from image_cache import image_cache
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get token from environment variable
TOKEN = os.getenv('DISCORD_TOKEN')
if not TOKEN:
    print("⚠️ ERROR: DISCORD_TOKEN not found in environment variables!")
    print("Please create a .env file with your token or set DISCORD_TOKEN environment variable.")
    exit(1) 

# Define intents
intents = discord.Intents.default()
intents.message_content = True # To read message content
intents.members = True # For member events

# Command prefix changed to "a"
bot = commands.Bot(command_prefix='a', intents=intents)

# Track active intro sessions to tránh lặp
ACTIVE_INTROS = set()

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')

@bot.event
async def on_message(message):
    # Ignore messages from the bot itself to prevent loops
    if message.author.bot:
        return
    await bot.process_commands(message)

# ============================================================================
# INTRO STORY DATA
# ============================================================================
FACTIONS = {
    "The Alliance": {
        "description": "Bảo vệ hòa bình, kỷ luật và danh dự.",
        "races": ["Human", "Elf", "Dwarf"],
    },
    "The Bloodbound": {
        "description": "Tôn sùng chiến trận, vinh quang từ vết sẹo.",
        "races": ["Orc", "Blood Elf", "Troll"],
    },
    "Fang and Claw": {
        "description": "Giữ nhịp sống hoang dã, hòa hợp tự nhiên.",
        "races": ["Beastman", "Lizardman", "Fishman"],
    },
    "The Underworld": {
        "description": "Kẻ trở lại từ cõi chết, khát khao tự do.",
        "races": ["Skeleton", "Undead", "Ghoul"],
    },
}

RACE_DETAILS = {
    "Human": {"desc": "Cân bằng, thích nghi tốt.", "effect": "+30% tỉ lệ rơi đồ", "avatar": "human.png"},
    "Elf": {"desc": "Tinh thông cung và phép.", "effect": "tạo Temporary Shield bằng với lượng mana tối đa hiện có", "avatar": "elf.png"},
    "Dwarf": {"desc": "Lì lợm, thợ rèn cừ khôi.", "effect": "+100% thể lực", "avatar": "drawf.png"},
    "Orc": {"desc": "Sức mạnh thô bạo.", "effect": "Máu càng ít tấn công cơ bản càng cao ", "avatar": "Orc.png"},
    "Blood Elf": {"desc": "Phép thuật và máu hòa quyện.", "effect": "chuyển đổi tất cả mana thành máu và sử dụng máu để xài skill", "avatar": "BloodElf.png"},
    "Troll": {"desc": "Hồi phục tự nhiên.", "effect": "khả năng tự hồi phục mỗi turn hồi 8% máu tối đa", "avatar": "troll.png"},
    "Beastman": {"desc": "Bản năng săn mồi.", "effect": "mỗi lượt trôi qua beastman được tăng 10% tấn công cơ bản và tối đa là 50%.", "avatar": "Beastman.png"},
    "Lizardman": {"desc": "Da vảy bền bỉ.", "effect": "Máu càng nhiều def càng cao và tối đa là 50%", "avatar": "lizardman.png"},
    "Fishman": {"desc": "Thủy chiến linh hoạt.", "effect": "+10% khả năng gây choáng", "avatar": "fishman.png"},
    "Skeleton": {"desc": "Xương trắng, lạnh lùng.", "effect": "miễn nhiểm dmg hiệu ứng slash và giảm 25% sát thương nhận vào", "avatar": "Skeleton.png"},
    "Undead": {"desc": "Sức sống tà ác.", "effect": "+100% res", "avatar": "undead.png"},
    "Ghoul": {"desc": "Thèm khát linh hồn.", "effect": "đòn đánh có thêm hiệu ứng Toxic", "avatar": "ghoul.png"},
}

INTRO_PAGES = [
    {
        "title": "🌟 Chào mừng đến với thế giới Grimmora 🌟",
        "description": (
            "Sức mạnh, Của cải, Danh vọng, bất cứ ai cũng muốn có được tất cả, "
            "đây là nơi các mạo hiểm giả khám phá những vùng đất nguy hiểm, "
            "thu thập cổ vật và chinh phục những hầm ngục khổng lồ.\n\n"
            "Hành trình của bạn bắt đầu từ đây..."
        ),
        "color": 0x3498db,
        "image": None
    },
    {
        "title": "🏳️ Chọn Phe Phái",
        "description": "Chọn phe phái (chi tiết ở trang sau).",
        "color": 0xe74c3c,
        "image": None
    },
    {
        "title": "🧬 Phe & Chủng tộc",
        "description": "Xem mô tả phe và chọn chủng tộc thuộc phe đó.",
        "color": 0x2ecc71,
        "image": None
    },
    {
        "title": "📜 Thông tin chủng tộc",
        "description": "Xem mô tả và hiệu ứng của chủng tộc đã chọn.",
        "color": 0xf39c12,
        "image": None
    },
    {
        "title": "🎮 Sẵn sàng bắt đầu?",
        "description": (
            "Tài khoản của bạn đã được tạo thành công!\n\n"
            "**Bạn nhận được:**\n"
            "• Level 1\n"
            "• Training Sword (vũ khí khởi đầu)\n"
            "• Ruined Core (core khởi đầu)\n"
            "• 100 Gold\n"
            "• 5 Minor Healing Potions\n\n"
            "Sử dụng `ahelp` để xem danh sách lệnh!\n"
            "Chúc bạn may mắn trên hành trình chinh phục Arcana! ⚔️"
        ),
        "color": 0x9b59b6,
        "image": None
    }
]


# ============================================================================
# INTRO STORY VIEW WITH NAVIGATION
# ============================================================================
class IntroView(View):
    """View với chọn phe phái, chủng tộc và điều hướng trang intro"""
    
    def __init__(self, user_id: int, pages: list):
        super().__init__(timeout=300)  # 5 minutes timeout
        self.user_id = user_id
        self.pages = pages
        self.current_page = 0
        self.selected_faction: Optional[str] = None
        self.selected_race: Optional[str] = None
        self.update_components()
    
    def update_components(self):
        """Cập nhật select + buttons theo trang hiện tại"""
        self.clear_items()
        
        # Page 2 (index 1): chọn faction
        if self.current_page == 1:
            options = [
                discord.SelectOption(label=name, description=data["description"], value=name)
                for name, data in FACTIONS.items()
            ]
            faction_select = FactionSelect(self, options)
            self.add_item(faction_select)
        
        # Page 3 (index 2): chọn race
        if self.current_page == 2:
            if self.selected_faction:
                races = FACTIONS[self.selected_faction]["races"]
                race_options = [discord.SelectOption(label=r, value=r) for r in races]
            else:
                race_options = [discord.SelectOption(label="Chọn phe ở trang trước", value="none", default=True, description="Quay lại để chọn phe phái")]
            race_select = RaceSelect(self, race_options)
            self.add_item(race_select)
        
        # Navigation buttons
        if self.current_page > 0:
            prev_button = Button(label="← Previous", style=discord.ButtonStyle.secondary)
            prev_button.callback = self.previous_page
            self.add_item(prev_button)
        
        if self.current_page < len(self.pages) - 1:
            # Disable Next nếu thiếu chọn ở trang 2/3
            disable_next = False
            if self.current_page == 1 and not self.selected_faction:
                disable_next = True
            if self.current_page == 2 and not self.selected_race:
                disable_next = True
            next_button = Button(label="Next →", style=discord.ButtonStyle.primary, disabled=disable_next)
            next_button.callback = self.next_page
            self.add_item(next_button)
        else:
            start_button = Button(label="🚀 Start Adventure", style=discord.ButtonStyle.success)
            start_button.callback = self.start_adventure
            self.add_item(start_button)
    
    def create_embed(self) -> discord.Embed:
        """Tạo embed cho trang hiện tại với trạng thái lựa chọn"""
        page = self.pages[self.current_page]
        embed = discord.Embed(
            title=page["title"],
            description=page["description"],
            color=page["color"]
        )
        
        if self.current_page == 1:
            # Trang chọn phe: chỉ liệt kê tên (mô tả ngắn <100 sẽ xem trang sau)
            lines = ["Chọn phe phái của bạn (Next để xem chi tiết):", ""]
            for name in FACTIONS.keys():
                picked = "✅" if self.selected_faction == name else "▫️"
                lines.append(f"{picked} **{name}**")
            embed.description = "\n".join(lines)
        elif self.current_page == 2:
            # Trang mô tả phe + chọn chủng tộc
            if not self.selected_faction:
                embed.description = "Hãy quay lại trang trước và chọn phe phái trước."
            else:
                faction = FACTIONS[self.selected_faction]
                lines = [f"**{self.selected_faction}** — {faction['description']}", "", "Chọn chủng tộc:"]
                for race in faction["races"]:
                    picked = "✅" if self.selected_race == race else "▫️"
                    lines.append(f"{picked} {race}")
                embed.description = "\n".join(lines)
                # Set image from attachment if race selected
                _, avatar_url = self.get_current_avatar()
                if avatar_url:
                    embed.set_image(url=avatar_url)
        elif self.current_page == 3:
            # Trang mô tả chủng tộc đã chọn
            if not self.selected_race:
                embed.description = "Hãy chọn chủng tộc ở trang trước."
            else:
                race_info = RACE_DETAILS.get(self.selected_race, {"desc": "", "effect": ""})
                embed.description = (
                    f"**{self.selected_race}**\n"
                    f"Mô tả: {race_info.get('desc', '')}\n"
                    f"Hiệu ứng: {race_info.get('effect', '')}"
                )
                # Set image from attachment
                _, avatar_url = self.get_current_avatar()
                if avatar_url:
                    embed.set_image(url=avatar_url)
        
        if page.get("image"):
            embed.set_image(url=page["image"])
        embed.set_footer(text=f"Page {self.current_page + 1}/{len(self.pages)}")
        return embed
    
    def get_current_avatar(self) -> tuple[discord.File | None, str | None]:
        """Get the avatar file for the current selected race, if any. Returns (file, attachment_url)"""
        if self.current_page == 2 and self.selected_race:
            avatar_filename = RACE_DETAILS.get(self.selected_race, {}).get("avatar")
            if avatar_filename:
                file = image_cache.get_image_file(avatar_filename)
                if file:
                    return file, f"attachment://{avatar_filename}"
        elif self.current_page == 3 and self.selected_race:
            avatar_filename = RACE_DETAILS.get(self.selected_race, {}).get("avatar")
            if avatar_filename:
                file = image_cache.get_image_file(avatar_filename)
                if file:
                    return file, f"attachment://{avatar_filename}"
        return None, None
    
    async def next_page(self, interaction: discord.Interaction):
        """Chuyển sang trang tiếp theo (có kiểm tra chọn)"""
        try:
            if interaction.user.id != self.user_id:
                await interaction.response.send_message("Đây không phải intro của bạn!", ephemeral=True)
                return
            if self.current_page == 1 and not self.selected_faction:
                await interaction.response.send_message("Hãy chọn một phe phái trước đã!", ephemeral=True)
                return
            if self.current_page == 2 and not self.selected_race:
                await interaction.response.send_message("Hãy chọn một chủng tộc trước đã!", ephemeral=True)
                return
            self.current_page += 1
            self.update_components()
            avatar_file, _ = self.get_current_avatar()
            if avatar_file:
                await interaction.response.edit_message(embed=self.create_embed(), view=self, attachments=[avatar_file])
            else:
                await interaction.response.edit_message(embed=self.create_embed(), view=self, attachments=[])
        except Exception as e:
            print(f"[IntroView.next_page] Error: {e}")
            if interaction.response.is_done():
                await interaction.followup.send("Đã có lỗi xảy ra, thử lại sau.", ephemeral=True)
            else:
                await interaction.response.send_message("Đã có lỗi xảy ra, thử lại sau.", ephemeral=True)
    
    async def previous_page(self, interaction: discord.Interaction):
        """Quay lại trang trước"""
        try:
            if interaction.user.id != self.user_id:
                await interaction.response.send_message("Đây không phải intro của bạn!", ephemeral=True)
                return
            self.current_page -= 1
            self.update_components()
            avatar_file, _ = self.get_current_avatar()
            if avatar_file:
                await interaction.response.edit_message(embed=self.create_embed(), view=self, attachments=[avatar_file])
            else:
                await interaction.response.edit_message(embed=self.create_embed(), view=self, attachments=[])
        except Exception as e:
            print(f"[IntroView.previous_page] Error: {e}")
            if interaction.response.is_done():
                await interaction.followup.send("Đã có lỗi xảy ra, thử lại sau.", ephemeral=True)
            else:
                await interaction.response.send_message("Đã có lỗi xảy ra, thử lại sau.", ephemeral=True)
    
    async def start_adventure(self, interaction: discord.Interaction):
        """Hoàn tất intro và bắt đầu game"""
        try:
            if interaction.user.id != self.user_id:
                await interaction.response.send_message("Đây không phải intro của bạn!", ephemeral=True)
                return
            if not self.selected_faction or not self.selected_race:
                await interaction.response.send_message("Bạn cần chọn phe phái và chủng tộc trước!", ephemeral=True)
                return
            await create_player_account(interaction.user.id, interaction.user.name, self.selected_faction, self.selected_race)
            embed = discord.Embed(
                title="✅ Tài khoản đã được tạo!",
                description=(
                    f"Chào mừng **{interaction.user.name}** đến với Arcana!\n\n"
                    f"• Phe phái: **{self.selected_faction}**\n"
                    f"• Chủng tộc: **{self.selected_race}**\n\n"
                    "Bạn có thể bắt đầu hành trình bằng các lệnh:\n"
                    "• `aprofile` - Xem thông tin nhân vật\n"
                    "• `ainventory` - Xem túi đồ\n"
                    "• `aexplore` - Khám phá và chiến đấu\n"
                    "• `ahelp` - Xem tất cả lệnh\n\n"
                    "Chúc bạn may mắn! ⚔️"
                ),
                color=0x00ff00
            )
            for item in self.children:
                item.disabled = True
            await interaction.response.edit_message(embed=embed, view=self)
            self.cleanup()
            self.stop()
        except Exception as e:
            print(f"[IntroView.start_adventure] Error: {e}")
            if interaction.response.is_done():
                await interaction.followup.send("Đã có lỗi xảy ra, thử lại sau.", ephemeral=True)
            else:
                await interaction.response.send_message("Đã có lỗi xảy ra, thử lại sau.", ephemeral=True)

    def cleanup(self):
        ACTIVE_INTROS.discard(self.user_id)

    async def on_timeout(self):
        self.cleanup()
        for item in self.children:
            item.disabled = True
        # Không edit message để tránh lỗi thiếu interaction


class FactionSelect(Select):
    """Select cho lựa chọn phe phái"""

    def __init__(self, view: IntroView, options: list[discord.SelectOption]):
        super().__init__(placeholder="Chọn phe phái", min_values=1, max_values=1, options=options)
        self.view_ref = view

    async def callback(self, interaction: discord.Interaction):
        try:
            if interaction.user.id != self.view_ref.user_id:
                await interaction.response.send_message("Đây không phải intro của bạn!", ephemeral=True)
                return
            self.view_ref.selected_faction = self.values[0]
            self.view_ref.selected_race = None  # Reset race when faction changes
            self.view_ref.update_components()
            avatar_file, _ = self.view_ref.get_current_avatar()
            if avatar_file:
                await interaction.response.edit_message(embed=self.view_ref.create_embed(), view=self.view_ref, attachments=[avatar_file])
            else:
                await interaction.response.edit_message(embed=self.view_ref.create_embed(), view=self.view_ref, attachments=[])
        except Exception as e:
            print(f"[FactionSelect.callback] Error: {e}")
            if interaction.response.is_done():
                await interaction.followup.send("Đã có lỗi xảy ra, thử lại sau.", ephemeral=True)
            else:
                await interaction.response.send_message("Đã có lỗi xảy ra, thử lại sau.", ephemeral=True)


class RaceSelect(Select):
    """Select cho lựa chọn chủng tộc"""

    def __init__(self, view: IntroView, options: list[discord.SelectOption]):
        super().__init__(placeholder="Chọn chủng tộc", min_values=1, max_values=1, options=options)
        self.view_ref = view

    async def callback(self, interaction: discord.Interaction):
        try:
            if interaction.user.id != self.view_ref.user_id:
                await interaction.response.send_message("Đây không phải intro của bạn!", ephemeral=True)
                return
            if self.values[0] == "none":
                await interaction.response.send_message("Hãy quay lại chọn phe trước.", ephemeral=True)
                return
            self.view_ref.selected_race = self.values[0]
            self.view_ref.update_components()
            avatar_file, _ = self.view_ref.get_current_avatar()
            if avatar_file:
                await interaction.response.edit_message(embed=self.view_ref.create_embed(), view=self.view_ref, attachments=[avatar_file])
            else:
                await interaction.response.edit_message(embed=self.view_ref.create_embed(), view=self.view_ref, attachments=[])
        except Exception as e:
            print(f"[RaceSelect.callback] Error: {e}")
            if interaction.response.is_done():
                await interaction.followup.send("Đã có lỗi xảy ra, thử lại sau.", ephemeral=True)
            else:
                await interaction.response.send_message("Đã có lỗi xảy ra, thử lại sau.", ephemeral=True)


# ============================================================================
# PLAYER DATA MANAGEMENT
# ============================================================================
def load_player_data() -> dict:
    """Load player data từ file JSON"""
    try:
        with open("player_data.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_player_data(data: dict):
    """Save player data vào file JSON"""
    with open("player_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


async def create_player_account(user_id: int, username: str, faction: str, race: str):
    """Tạo tài khoản mới cho player"""
    player_data = load_player_data()
    
    # Check if already exists
    if str(user_id) in player_data:
        return False
    
    # Create new account
    player_data[str(user_id)] = {
        "username": username,
        "faction": faction,
        "race": race,
        "level": 1,
        "exp": 0,
        "gold": 100,
        "magic_stones": 0,
        "stats": {
            "vigor": 10,
            "strength": 10,
            "dexterity": 10,
            "intelligence": 10,
            "faith": 10,
            "arcane": 10
        },
        "inventory": {
            "weapons": ["training_sword"],
            "cores": ["ruined_core"],
            "potions": {"minor_healing_potion": 5},
            "materials": {}
        },
        "equipped": {
            "weapon": "training_sword",
            "core": "ruined_core"
        },
        "area": "area_1",
        "created_at": str(discord.utils.utcnow())
    }
    
    save_player_data(player_data)
    return True


def check_player_exists(user_id: int) -> bool:
    """Kiểm tra xem player đã có account chưa"""
    player_data = load_player_data()
    return str(user_id) in player_data


# ============================================================================
# BOT EVENTS
# ============================================================================
@bot.event
async def on_ready():
    print(f'✅ Bot logged in as {bot.user}!')
    print(f'📝 Command prefix: "a"')
    print(f'🔗 Syncing slash commands...')
    
    try:
        synced = await bot.tree.sync()
        print(f'✅ Synced {len(synced)} slash command(s)')
    except Exception as e:
        print(f'❌ Failed to sync commands: {e}')


# ============================================================================
# COMMANDS - PREFIX "a"
# ============================================================================
@bot.command(name="start", aliases=["begin"])
async def start_game(ctx):
    """Bắt đầu game và tạo tài khoản (prefix command: astart)"""
    user_id = ctx.author.id
    
    # Check if player already exists
    if check_player_exists(user_id):
        embed = discord.Embed(
            title="⚠️ Tài khoản đã tồn tại",
            description="Bạn đã có tài khoản rồi! Sử dụng `aprofile` để xem thông tin.",
            color=0xff9900
        )
        await ctx.send(embed=embed)
        return

    # Prevent duplicate intro sessions
    if user_id in ACTIVE_INTROS:
        await ctx.send("Bạn đang mở intro rồi, hãy dùng cửa sổ trước hoặc đợi hết timeout (5 phút).", mention_author=False)
        return
    ACTIVE_INTROS.add(user_id)
    
    # Create intro view
    view = IntroView(user_id, INTRO_PAGES)
    embed = view.create_embed()
    
    await ctx.send(embed=embed, view=view)


# ============================================================================
# SLASH COMMANDS
# ============================================================================
@bot.tree.command(name="start", description="Bắt đầu game và tạo tài khoản")
async def slash_start(interaction: discord.Interaction):
    """Bắt đầu game và tạo tài khoản (slash command: /start)"""
    user_id = interaction.user.id
    
    # Check if player already exists
    if check_player_exists(user_id):
        embed = discord.Embed(
            title="⚠️ Tài khoản đã tồn tại",
            description="Bạn đã có tài khoản rồi! Sử dụng `aprofile` để xem thông tin.",
            color=0xff9900
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    # Prevent duplicate intro sessions
    if user_id in ACTIVE_INTROS:
        await interaction.response.send_message("Bạn đang mở intro rồi, hãy dùng cửa sổ trước hoặc đợi hết timeout (5 phút).", ephemeral=True)
        return
    ACTIVE_INTROS.add(user_id)
    
    # Create intro view
    view = IntroView(user_id, INTRO_PAGES)
    embed = view.create_embed()
    
    await interaction.response.send_message(embed=embed, view=view)


# ============================================================================
# RUN BOT
# ============================================================================
if __name__ == "__main__":
    # Uncomment the line below if deploying to free hosting (Render, etc.)
    # from keep_alive import keep_alive
    # keep_alive()
    
    print("Starting Discord RPG Bot...")
    bot.run(TOKEN)

