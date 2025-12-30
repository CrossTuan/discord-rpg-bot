# 🎮 Discord RPG Game Bot

Bot game RPG hoàn chỉnh trên Discord với hệ thống chiến đấu, trang bị, rune và tiến triển.

## ✨ Tính Năng

- 🏰 **4 Phe Phái**: The Alliance, The Bloodbound, Fang and Claw, The Underworld
- 👥 **12 Chủng Tộc**: Mỗi chủng tộc có hiệu ứng độc đáo
- ⚔️ **Hệ Thống Chiến Đấu**: Tiered crit system, weapon scaling, elemental damage
- 🛡️ **Trang Bị**: Weapons, armor, accessories với rune slots
- 💎 **Rune System**: 6 loại rune với expansion system
- 📊 **Progression**: EXP, level up, stat scaling
- 👾 **Enemies**: Normal, Elite, Boss với loot tables

## 🚀 Quick Start (Local)

### 1. Cài Đặt Dependencies
```bash
pip install -r requirements.txt
```

### 2. Tạo File `.env`
Tạo file `.env` trong thư mục project:
```env
DISCORD_TOKEN=your_discord_bot_token_here
```

### 3. Chạy Bot
```bash
python main.py
```

## 🎮 Commands

### Prefix: `a`
- `astart` - Bắt đầu game và tạo tài khoản
- `aprofile` - Xem thông tin nhân vật (coming soon)
- `ainventory` - Xem inventory (coming soon)
- `ahelp` - Danh sách lệnh (coming soon)

### Slash Commands
- `/start` - Bắt đầu game và tạo tài khoản

## 📦 Cấu Trúc Project

```
gamediscord/
├── main.py                  # Entry point, Discord bot
├── image_cache.py          # Image caching system
├── keep_alive.py           # Keep-alive web server (for free hosting)
├── combat.py               # Combat mechanics
├── enemies.py              # Enemy definitions
├── equipment.py            # Weapons, armor system
├── runes.py                # Rune system
├── stats.py                # Character stats
├── skills.py               # Skills and abilities
├── item_catalog.py         # Item pricing
├── inventory.py            # Inventory management
├── races_factions.py       # Race/faction data
├── player_data.json        # Player save data
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (DO NOT COMMIT)
├── .gitignore              # Git ignore rules
├── Procfile                # For Railway/Heroku deployment
├── runtime.txt             # Python version specification
└── img/                    # Image assets
    └── character avatar/   # Character avatars
```

## 🌐 Deploy Online

Xem hướng dẫn chi tiết trong [DEPLOY_GUIDE.md](DEPLOY_GUIDE.md)

### Nhanh Nhất: Railway
1. Push code lên GitHub
2. Vào https://railway.app/ và connect repo
3. Thêm environment variable `DISCORD_TOKEN`
4. Bot sẽ tự động deploy!

### Miễn Phí: Render
1. Push code lên GitHub
2. Vào https://render.com/ và tạo Web Service
3. Connect repo, set start command: `python main.py`
4. Thêm environment variable `DISCORD_TOKEN`

## 🔧 Configuration

### Environment Variables
- `DISCORD_TOKEN` (Required) - Discord bot token

### Bot Intents
Bot cần các intents sau (enable trong Discord Developer Portal):
- Message Content Intent
- Server Members Intent

## 📝 Game Mechanics

### Combat System
- **Tiered Crit**: `1 + tier * (crit_damage - 1)`
- **Weapon Scaling**: `base_attack + (STR×scaling + DEX×scaling + ...)`
- **Healing Crit**: Fixed 1.5× multiplier

### Progression
- **EXP Table**: Level 1-50 với exponential scaling
- **Vigor to HP**: `(100 + vigor×5) × (1 + vigor×0.05)`

### Rune System
- **Expansion Runes**: Doubles capacity permanently
- **Capacity Scaling**: Scales with weapon level after expansion

## 🐛 Troubleshooting

### Bot không kết nối?
1. Kiểm tra token trong `.env` file
2. Đảm bảo intents đã được enable trong Discord Developer Portal
3. Check internet connection

### Lỗi "DISCORD_TOKEN not found"?
- Tạo file `.env` với token của bạn
- Hoặc set environment variable: `export DISCORD_TOKEN="your_token"`

### Bot bị duplicate messages?
- Đảm bảo chỉ chạy 1 instance của bot
- Check code đã có `on_message` event để ignore bot messages

## 📚 Documentation

- [Combat System](COMBAT_SKILLS.md)
- [Rune System](RUNE_EXPANSION_SYSTEM.md)
- [Progression](PROGRESSION_SYSTEM.md)
- [Items](ITEM_SYSTEM.md)
- [Deployment Guide](DEPLOY_GUIDE.md)

## 🤝 Contributing

1. Fork the project
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Credits

- Discord.py library
- Flask for keep-alive server
- Pillow for image handling

## 📞 Support

Có vấn đề? Tạo issue trên GitHub hoặc liên hệ qua Discord.

---

**Made with ❤️ for Discord RPG enthusiasts**
