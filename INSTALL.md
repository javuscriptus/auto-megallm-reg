# 🚀 Quick Installation Guide

## 📢 Join Our Telegram Channel!
**🔗 [https://t.me/AI3aEball](https://t.me/AI3aEball)**

Stay updated with latest AI tools, news, and script updates!

---

## 3 Steps to Start (Choose Your Method)

### 🎯 Method 1: Interactive Setup (Easiest!)

```bash
# 1. Install
pip install requests

# 2. Run setup wizard
python register.py --setup

# 3. Start registration
python register.py
```

The setup wizard will guide you through everything!

### 📝 Method 2: Manual Configuration

### 1️⃣ Install Dependencies
```bash
pip install requests
```

### 2️⃣ Configure Your Settings

Copy the example config:
```bash
cp config.example.json config.json
```

Or create `config.json` manually:
```json
{
  "referral_code": "YOUR_REFERRAL_CODE",
  "password": "YourPassword123!",
  "proxy_api": {
    "enabled": false
  },
  "emails": [
    "your.email1@domain.com",
    "your.email2@domain.com"
  ],
  "names": [
    "John Smith",
    "Jane Doe"
  ]
}
```

**Required:**
- Replace `YOUR_REFERRAL_CODE` with your actual MegaLLM referral code
- Add your email addresses to the `emails` array
- Add corresponding names to the `names` array
- Set your preferred password

### 3️⃣ Run
```bash
python register.py
```

## What Happens Next?

1. Script shows your configuration
2. You confirm to continue (type `yes`)
3. For each email:
   - Script registers the account
   - You check your email for OTP code
   - You enter the OTP code in console
   - Script completes verification and saves API key
4. All accounts saved to `accounts.json`

## With Proxy API (Optional)

If you want to use different IP for each registration:

```json
{
  "referral_code": "YOUR_CODE",
  "password": "YourPassword",
  "proxy_api": {
    "enabled": true,
    "url": "http://your-proxy-api.com/get-proxy"
  },
  "emails": ["email@domain.com"],
  "names": ["Name"]
}
```

Your proxy API must return JSON:
```json
{
  "proxy": "http://ip:port"
}
```

## Done! 🎉

That's it! Check `accounts.json` for all your registered accounts and API keys.

---

## 📢 Join Our Community!

**Telegram: [https://t.me/AI3aEball](https://t.me/AI3aEball)**

Get:
- 🤖 Latest AI tools and services
- 📰 AI news and updates
- 💡 Tips and guides
- 🚀 New script features

---

**See [README.md](README.md) for full documentation.**

**📢 Don't forget to join: [https://t.me/AI3aEball](https://t.me/AI3aEball)**
