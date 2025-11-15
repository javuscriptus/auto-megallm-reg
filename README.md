# 🤖 MegaLLM.io Registration Script

Automated account registration for [megallm.io](https://megallm.io) with support for manual OTP verification, referral codes, and proxy rotation.

---

## 📢 Join Our Telegram Channel!

**🔗 [https://t.me/AI3aEball](https://t.me/AI3aEball)**

Stay updated with:
- 🤖 Latest AI tools and services
- 📰 AI news and trends
- 💡 Tips and tricks
- 🚀 New features and updates

---

## ✨ Features

- ✅ **Works without proxy!** Simple registration mode included
- ✅ Sequential registration with manual OTP input
- ✅ **Interactive setup mode** - configure via terminal prompts
- ✅ **Random name selection** from names pool
- ✅ Referral code support
- ✅ Proxy API integration for IP rotation (optional)
- ✅ Simple JSON configuration
- ✅ Automatic API key retrieval
- ✅ Full verification cycle
- ✅ Session management

## 🚀 Quick Start

### Method 1: Interactive Setup (Recommended for Beginners)

```bash
# Install dependencies
pip install requests

# Run interactive setup
python register.py --setup
```

The script will guide you through:
1. Enter your referral code
2. Set password for accounts
3. Add email addresses
4. Add names pool (optional, random selection)
5. Configure proxy (optional)

Then run:
```bash
python register.py
```

### Method 2: Manual Configuration

### 1. Install Dependencies

```bash
pip install requests
```

### 2. Configure Settings

Edit `config.json`:

```json
{
  "referral_code": "YOUR_REFERRAL_CODE",
  "password": "!123QWEasd",
  "proxy_api": {
    "enabled": false,
    "url": "http://your-proxy-api.com/get-proxy"
  },
  "emails": [
    "user1@yourdomain.com",
    "user2@yourdomain.com"
  ],
  "names": [
    "John Smith",
    "Jane Doe",
    "Michael Johnson",
    "Sarah Williams"
  ]
}
```

**Required settings:**
- `referral_code` - Your MegaLLM referral code
- `password` - Password for all accounts
- `emails` - List of email addresses to register
- `names` - Pool of names (randomly assigned to accounts)

**Optional settings:**
- `proxy_api.enabled` - Enable proxy rotation (default: false, **works without proxy!**)
- `proxy_api.url` - URL of your proxy API (only if enabled)

**Note:** Names are randomly selected from the pool for each account, so you don't need exactly one name per email.

### 3. Run Registration

```bash
python register.py
```

### 4. Process

For each account:
1. Script registers the account → you see success message ✅
2. Check your email for OTP code 📧
3. Enter the code in console → script verifies ✅
4. Script retrieves API key → saves all data 💾
5. Moves to next account (3 second delay) ⏭️

## 📖 Usage

### Basic Registration

```bash
python register.py
```

The script will:
- Load configuration from `config.json`
- Register accounts one by one
- Ask for OTP code for each account
- Randomly assign names from your names pool
- Save all data to `accounts.json`

**💡 Works without proxy!** Just set `"enabled": false` in proxy_api config.

### Interactive Setup

First time using? Try interactive mode:

```bash
python register.py --setup
```

This will walk you through all configuration steps!

### Verify Account Later

If you skipped verification or it failed:

```bash
python register.py verify <email> <otp> <password>
```

Example:
```bash
python register.py verify user@domain.com 123456 !123QWEasd
```

### Get Help

```bash
python register.py --help
```

---

## 📢 Stay Connected

**Join our Telegram channel for updates!**
🔗 [https://t.me/AI3aEball](https://t.me/AI3aEball)

---

## 🔧 Configuration

### Basic Setup

Minimal `config.json`:

```json
{
  "referral_code": "REF-ABC123XYZ",
  "password": "!123QWEasd",
  "proxy_api": {
    "enabled": false
  },
  "emails": [
    "llm1@nekrasov.email",
    "llm2@nekrasov.email"
  ],
  "names": [
    "John Smith",
    "Jane Doe"
  ]
}
```

### With Proxy API

```json
{
  "referral_code": "REF-ABC123XYZ",
  "password": "!123QWEasd",
  "proxy_api": {
    "enabled": true,
    "url": "http://proxy-api.com/get-proxy",
    "format": "http://user:pass@ip:port"
  },
  "emails": ["user@domain.com"],
  "names": ["John Smith"]
}
```

**Proxy API Requirements:**
- Must return JSON with `proxy` field
- Proxy format: `http://ip:port` or `http://user:pass@ip:port`
- New proxy is requested for each registration

Example proxy API response:
```json
{
  "proxy": "http://user:pass@123.45.67.89:8080",
  "country": "US",
  "type": "http"
}
```

## 📁 Output

All registered accounts are saved to `accounts.json`:

```json
[
  {
    "email": "user@domain.com",
    "password": "!123QWEasd",
    "name": "John Smith",
    "verified": true,
    "userId": "69175076b9db475f6d14b980",
    "apiKey": "sk-mega-9373e01bc94416cac0c3c9f32577970365b7a9b0...",
    "sessionToken": "session_1763135608845_21e8mwzlyla",
    "created_at": "2025-11-14T18:53:27.123456",
    "verified_at": "2025-11-14T18:53:29.654321"
  }
]
```

**Important fields:**
- `email` - Account email
- `password` - Account password
- `apiKey` - MegaLLM.io API key (use this!) ⭐
- `userId` - User ID
- `verified` - Verification status

## 🔄 Registration Process

### Step-by-Step Flow

1. **Load homepage** - Establish session with megallm.io
2. **POST /api/auth/signup** - Register account with email, password, name, referralCode
3. **Manual OTP input** - User checks email and enters OTP code
4. **POST /api/auth/verify** - Verify email with OTP, get userId and apiKey
5. **GET /api/auth/csrf** - Get CSRF token for login
6. **POST /api/auth/callback/credentials** - Login with credentials
7. **GET /api/auth/session** - Establish session, get sessionToken
8. **Save data** - Store all account data to accounts.json

### With Proxy Rotation

When proxy API is enabled:
- New proxy is requested before each registration
- Each account uses different IP address
- Helps avoid rate limiting and blocks

## 💡 Use Cases

### Case 1: Simple Registration (No Proxy)

```json
{
  "referral_code": "REF-ABC123",
  "password": "MyPassword123!",
  "proxy_api": {"enabled": false},
  "emails": ["email1@domain.com", "email2@domain.com"],
  "names": ["User One", "User Two"]
}
```

Run: `python register.py`

### Case 2: With Proxy API

```json
{
  "referral_code": "REF-ABC123",
  "password": "MyPassword123!",
  "proxy_api": {
    "enabled": true,
    "url": "http://my-proxy-service.com/api/get-proxy"
  },
  "emails": ["email1@domain.com", "email2@domain.com"],
  "names": ["User One", "User Two"]
}
```

Run: `python register.py`

Each account will use a different IP address from your proxy service.

### Case 3: Verify Later

If you skipped OTP verification:

```bash
python register.py verify email1@domain.com 123456 MyPassword123!
```

## 🛠️ Proxy API Integration

### Your Proxy API Requirements

Your proxy API endpoint should return JSON:

```json
{
  "proxy": "http://username:password@ip:port"
}
```

Or simple format:

```json
{
  "proxy": "http://ip:port"
}
```

### Supported Proxy Formats

- `http://ip:port`
- `http://user:pass@ip:port`
- `https://ip:port`
- `https://user:pass@ip:port`
- `socks5://ip:port`
- `socks5://user:pass@ip:port`

### Example Proxy API Services

Popular proxy API services you can use:

1. **WebShare.io**
   ```
   https://proxy.webshare.io/api/v2/proxy/list/
   ```

2. **Bright Data (Luminati)**
   ```
   http://brd-customer-YOUR_ID-zone-YOUR_ZONE.brd.superproxy.io:22225
   ```

3. **SmartProxy**
   ```
   http://user:pass@gate.smartproxy.com:7000
   ```

4. **Custom API**
   Build your own proxy rotation API that returns JSON with proxy field.

## 📊 Example Session

```
🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀
MegaLLM.io Registration Script
🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀 🚀

📋 Configuration:
   Accounts: 2
   Referral Code: REF-ABC123
   Password: !123QWEasd
   Proxy: Enabled

Continue with registration? (yes/no): yes

######################################################################
Account 1/2
######################################################################

======================================================================
[*] Registering: user1@domain.com
    Referral: REF-ABC123
======================================================================

[*] Requesting new proxy from API...
[+] Proxy obtained: 123.45.67.89:8080
[*] Loading homepage...
[+] Homepage loaded: 200
[*] Sending registration request...
    Status: 200
[+] Registration successful!
    Message: Verification code sent! Please check your email...

✅ Registration successful!
   Check your email for OTP code

──────────────────────────────────────────────────────────────────────
📧 Email: user1@domain.com
   Enter the OTP code from your email
──────────────────────────────────────────────────────────────────────
OTP code (or 'skip'): 123456

======================================================================
[*] Verifying: user1@domain.com
    OTP: 123456
======================================================================

[*] Sending OTP verification...
    Status: 200
[+] Email verified!
    User ID: 69175076b9db475f6d14b980
    API Key: sk-mega-9373e01bc94416cac0c3c9f32577...

[*] Getting CSRF token...
[*] Logging in...
[*] Establishing session...
[+] Session established!
    Session Token: session_1763135608845_21e8mwzly...
[+] Account saved to accounts.json

✅ Verification successful!
   API Key: sk-mega-9373e01bc94416cac0c3c9f32577970365b7...

⏳ Waiting 3 seconds...

======================================================================
📊 Summary
======================================================================
Total: 2
Registered: 2 ✅
Verified: 2 ✅
Failed: 0 ❌

Data saved to: accounts.json
======================================================================
```

## ⚠️ Important Notes

### Referral Codes
- 1 referral code works for 10 accounts
- If you have 15 accounts, you need 2 codes
- Update `referral_code` in `config.json`

### OTP Codes
- Valid for 10 minutes
- Sent to your email
- Enter in console when prompted
- Can skip and verify later

### Proxy API
- Optional feature
- Helps avoid rate limiting
- Each account uses different IP
- Must return JSON with `proxy` field

### Rate Limiting
- 3 second delay between accounts
- Use proxy rotation for better results
- Don't register too many accounts at once

## 🐛 Troubleshooting

### "Please update referral_code in config.json"
- Open `config.json`
- Replace `YOUR_REFERRAL_CODE` with your actual code

### "Config file not found"
- Make sure `config.json` exists
- Copy from the example above

### "OTP verification failed"
- Check OTP code is correct
- Make sure code hasn't expired (10 min)
- Try getting new code

### "Proxy API error"
- Check proxy API URL is correct
- Make sure API returns JSON with `proxy` field
- Set `enabled: false` to disable proxy

### SSL Certificate Error
- Script automatically disables SSL verification
- Safe for this use case

## 📦 Files

- `register.py` - Main registration script
- `config.json` - Configuration file (edit this!)
- `accounts.json` - Output file with all accounts
- `README.md` - This file

## 🔐 Security

- ⚠️ Don't commit `config.json` with real passwords to Git
- ⚠️ Don't share `accounts.json` - contains API keys
- ✅ Files are in `.gitignore`
- ✅ Keep your API keys safe

## 📝 License

MIT License - Feel free to use and modify!

## 🆘 Support

Issues? Questions?
- Check this README
- Review `config.json` settings
- Make sure all required fields are filled

---

## 📢 Join Our Community!

**Telegram Channel: [https://t.me/AI3aEball](https://t.me/AI3aEball)**

Get access to:
- 🤖 Latest AI tools and services
- 📰 Breaking AI news
- 💡 Tips, tricks, and guides
- 🚀 Script updates and new features
- 💬 Community support

---

**Made with ❤️ for automated MegaLLM.io registration**

**Don't forget to join:** [https://t.me/AI3aEball](https://t.me/AI3aEball)
