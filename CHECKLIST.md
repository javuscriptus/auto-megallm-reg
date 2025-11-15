# ✅ Setup Checklist

## 📢 First Things First!
**Join our Telegram channel: [https://t.me/AI3aEball](https://t.me/AI3aEball)**
Get latest AI tools, news, and script updates!

---

Before running the script, make sure you have completed all steps:

## Prerequisites

- [ ] Python 3.x installed
- [ ] `pip install requests` completed

## Configuration

- [ ] Created `config.json` (copy from `config.example.json`)
- [ ] Updated `referral_code` with your actual code
- [ ] Added your email addresses to `emails` array
- [ ] Added corresponding names to `names` array
- [ ] Set your preferred `password`

## Optional: Proxy Setup

- [ ] Have proxy API endpoint ready
- [ ] Set `proxy_api.enabled` to `true`
- [ ] Set `proxy_api.url` to your proxy API endpoint
- [ ] Verified proxy API returns JSON with `proxy` field

## Ready to Run

- [ ] Email inbox is accessible for OTP codes
- [ ] Ready to enter OTP codes manually
- [ ] Estimated time: ~2 minutes per account
- [ ] Joined Telegram channel: https://t.me/AI3aEball ✅

## Run

💡 **First time?** Try interactive setup:
```bash
python register.py --setup
```

Or run directly:
```bash
python register.py
```

## After Registration

- [ ] All accounts saved to `accounts.json`
- [ ] Backup `accounts.json` (contains API keys!)
- [ ] Test API keys work

## For Distribution

- [ ] Remove your `config.json` before sharing
- [ ] Include `config.example.json` for users
- [ ] Include `README.md` and `INSTALL.md`
- [ ] Remind users to update referral code

---

**All done? Run:** `python register.py` 🚀
