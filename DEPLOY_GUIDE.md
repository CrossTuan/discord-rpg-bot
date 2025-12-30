# 🚀 Hướng Dẫn Chạy Bot Discord Online

## 🎯 Mục Đích
Bot Discord cần chạy 24/7 trên server online để người chơi có thể sử dụng bất cứ lúc nào.

---

## ✅ Các Lựa Chọn Hosting Miễn Phí & Trả Phí

### 1. **Railway.app** (Recommended - Miễn phí $5/tháng)
- ✅ Free tier: $5 credit/tháng (đủ cho bot nhỏ)
- ✅ Deploy tự động từ GitHub
- ✅ Dễ setup
- ✅ Hỗ trợ Python, PostgreSQL, Redis

**Bước Setup Railway:**
```bash
# 1. Đăng ký Railway: https://railway.app/
# 2. Cài Railway CLI
npm install -g @railway/cli

# 3. Login và init project
railway login
railway init

# 4. Deploy
railway up
```

---

### 2. **Render.com** (Miễn phí)
- ✅ 750 giờ/tháng miễn phí
- ✅ Auto-deploy từ GitHub
- ⚠️ Bot sẽ sleep sau 15 phút không dùng (cần keep-alive)

**Bước Setup Render:**
1. Tạo tài khoản: https://render.com/
2. New → Web Service
3. Connect GitHub repo
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `python main.py`

---

### 3. **Heroku** (Trả phí từ 11/2022)
- ⚠️ Không còn free tier
- Giá: $7/tháng cho hobby dyno

---

### 4. **VPS Trả Phí** (Tốt nhất cho production)

**DigitalOcean, Vultr, Linode:**
- Giá: $4-6/tháng
- ✅ Full control
- ✅ CPU/RAM dedicated
- ✅ Không giới hạn uptime

**Oracle Cloud (Free Tier):**
- ✅ 2 VM miễn phí vĩnh viễn
- ✅ 1GB RAM mỗi VM
- ⚠️ Cần setup thủ công

---

## 📦 Chuẩn Bị Deploy

### 1. Cập Nhật `requirements.txt`
Đảm bảo file có đầy đủ dependencies:
```txt
discord.py
flask
pillow
python-dotenv
```

### 2. Tạo File `.env` (Bảo Mật Token)
Tạo file `.env` trong thư mục project:
```env
DISCORD_TOKEN=MTQ1MjU3Mjk1Mjc0NTg3MzQ4MA.GUz3b4.bzpNdT0YvpdmH28BHqP0xZltK2gGiEdeF5MPDM
```

**⚠️ QUAN TRỌNG:** Thêm `.env` vào `.gitignore`:
```gitignore
.env
__pycache__/
*.pyc
player_data.json
.vscode/
```

### 3. Cập Nhật `main.py` để Load Token Từ `.env`
Code đã được update để dùng `python-dotenv`.

### 4. Tạo `Procfile` (Cho Heroku/Railway)
```procfile
worker: python main.py
```

### 5. Tạo `runtime.txt` (Chỉ định Python version)
```txt
python-3.12.0
```

---

## 🚀 Deploy Lên Railway (Recommended)

### Bước 1: Push Code Lên GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

### Bước 2: Deploy Trên Railway
1. Vào https://railway.app/
2. Đăng nhập bằng GitHub
3. Click **"New Project"** → **"Deploy from GitHub repo"**
4. Chọn repo của bạn
5. Railway sẽ tự động detect Python và install dependencies
6. Thêm Environment Variable:
   - Key: `DISCORD_TOKEN`
   - Value: (Token của bot)

### Bước 3: Start Bot
- Railway sẽ tự động chạy `python main.py`
- Kiểm tra logs để xem bot đã online

---

## 🚀 Deploy Lên Render

### Bước 1: Push Code Lên GitHub (Giống Railway)

### Bước 2: Deploy Trên Render
1. Vào https://render.com/
2. Click **"New +"** → **"Web Service"**
3. Connect GitHub repo
4. Cấu hình:
   - **Name**: discord-rpg-bot
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python main.py`
   - **Instance Type**: Free

### Bước 3: Thêm Environment Variables
- Key: `DISCORD_TOKEN`
- Value: (Token của bot)

### Bước 4: Deploy
- Click **"Create Web Service"**
- Đợi 2-3 phút để deploy

---

## 🐳 Deploy Với Docker (Advanced)

### 1. Tạo `Dockerfile`
```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

### 2. Build và Run
```bash
docker build -t discord-rpg-bot .
docker run -d --name rpg-bot \
  -e DISCORD_TOKEN="YOUR_TOKEN_HERE" \
  discord-rpg-bot
```

---

## 🔧 Keep-Alive (Cho Free Tier)

Một số hosting miễn phí như Render sẽ sleep bot sau 15 phút không hoạt động. Để giữ bot luôn online:

### Tạo `keep_alive.py`:
```python
from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()
```

### Thêm vào `main.py`:
```python
from keep_alive import keep_alive

# Trước khi chạy bot
keep_alive()
bot.run(TOKEN)
```

### Sử dụng UptimeRobot:
1. Đăng ký https://uptimerobot.com/
2. Tạo monitor HTTP(s) với URL của Render app
3. Ping mỗi 5 phút để giữ bot online

---

## ✅ Checklist Trước Khi Deploy

- [ ] Code đã commit lên GitHub
- [ ] `.env` file đã được thêm vào `.gitignore`
- [ ] `requirements.txt` đầy đủ dependencies
- [ ] Token được lưu trong environment variable
- [ ] Procfile/runtime.txt đã được tạo (nếu dùng Heroku/Railway)
- [ ] Test bot trên local trước khi deploy

---

## 🐛 Troubleshooting

### Bot không online sau khi deploy?
1. Kiểm tra logs trên hosting platform
2. Đảm bảo `DISCORD_TOKEN` environment variable đã được set đúng
3. Check intents đã enable trong Discord Developer Portal

### Bot bị crash liên tục?
1. Xem error logs
2. Kiểm tra RAM usage (có thể cần upgrade plan)
3. Đảm bảo tất cả dependencies đã được install

### Bot sleep sau 15 phút (Render)?
- Sử dụng keep-alive script và UptimeRobot như hướng dẫn ở trên

---

## 📚 Resources

- **Railway**: https://railway.app/
- **Render**: https://render.com/
- **Discord.py Docs**: https://discordpy.readthedocs.io/
- **Python Dotenv**: https://pypi.org/project/python-dotenv/

---

## 💡 Khuyến Nghị

**Cho Development/Testing:**
→ Chạy local trên máy tính

**Cho Production (Bot thật):**
→ Railway hoặc VPS trả phí ($4-6/tháng) cho tốc độ và uptime tốt nhất

**Cho Hobbyist (Bot nhỏ, ít người dùng):**
→ Render free tier + UptimeRobot keep-alive
