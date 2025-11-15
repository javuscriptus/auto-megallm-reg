#!/usr/bin/env python3
"""
MegaLLM.io Registration Script - Production Version
Supports proxy rotation and easy email/referral configuration

🔗 Join our Telegram channel: https://t.me/AI3aEball
📢 Stay updated with latest AI news and tools!
"""

import requests
import time
import json
import os
import random
from typing import Dict, Optional, List
from datetime import datetime
from PIL import Image
import io
import base64
from pathlib import Path


class CaptchaHandler:
    """Handle CAPTCHA detection, display, and solving"""

    def __init__(self, captcha_dir: str = "captchas", debug: bool = True):
        """Initialize CAPTCHA handler"""
        self.captcha_dir = Path(captcha_dir)
        self.captcha_dir.mkdir(exist_ok=True)
        self.debug = debug

    def log_debug(self, message: str):
        """Debug logging"""
        if self.debug:
            print(f"[DEBUG] {message}")

    def detect_captcha(self, response: requests.Response) -> Optional[Dict]:
        """
        Detect CAPTCHA challenge in API response

        Args:
            response: API response object

        Returns:
            Dict with CAPTCHA data if detected, None otherwise
        """
        try:
            self.log_debug(
                f"Checking response for CAPTCHA (status: {response.status_code})")

            # Check status codes that might indicate CAPTCHA
            if response.status_code in [400, 422, 429, 403]:
                try:
                    data = response.json()
                    self.log_debug(
                        f"Response data: {json.dumps(data, indent=2)[:200]}")

                    # Check for CAPTCHA error message
                    error_msg = data.get('error', '').lower()
                    message = data.get('message', '').lower()

                    if 'captcha' in error_msg or 'captcha' in message:
                        self.log_debug(
                            "CAPTCHA requirement detected in error message")
                        return {
                            'required': True,
                            'token': data.get('captchaToken') or data.get('token') or data.get('challenge_id'),
                            'image_url': data.get('captchaUrl') or data.get('imageUrl') or data.get('challenge_url'),
                            'image_base64': data.get('captchaImage') or data.get('image'),
                            'type': data.get('captchaType', 'image'),
                            'message': data.get('error') or data.get('message', 'CAPTCHA verification required'),
                            'needs_fetch': True  # Flag to fetch CAPTCHA separately
                        }

                    # Check for CAPTCHA data keys
                    if any(key in data for key in ['captcha', 'captchaToken', 'challenge', 'captcha_required']):
                        self.log_debug("CAPTCHA data found in response")
                        return {
                            'required': True,
                            'token': data.get('captchaToken') or data.get('token') or data.get('challenge_id'),
                            'image_url': data.get('captchaUrl') or data.get('imageUrl') or data.get('challenge_url'),
                            'image_base64': data.get('captchaImage') or data.get('image'),
                            'type': data.get('captchaType', 'image'),
                            'message': data.get('message', 'CAPTCHA verification required'),
                            'needs_fetch': False
                        }
                except json.JSONDecodeError:
                    self.log_debug("Failed to parse JSON response")

            # Check for CAPTCHA in successful response
            elif response.status_code == 200:
                try:
                    data = response.json()
                    if data.get('captchaRequired') or data.get('requiresCaptcha'):
                        self.log_debug("CAPTCHA required flag in 200 response")
                        return {
                            'required': True,
                            'token': data.get('captchaToken'),
                            'image_url': data.get('captchaUrl'),
                            'image_base64': data.get('captchaImage'),
                            'type': data.get('captchaType', 'image'),
                            'message': 'CAPTCHA verification required',
                            'needs_fetch': True
                        }
                except:
                    pass

        except Exception as e:
            self.log_debug(f"CAPTCHA detection error: {e}")

        self.log_debug("No CAPTCHA detected")
        return None

    def fetch_captcha(self, session: requests.Session, base_url: str) -> Optional[Dict]:
        """
        Fetch CAPTCHA from server if not included in error response

        Args:
            session: Requests session
            base_url: Base URL of the service

        Returns:
            Dict with CAPTCHA data or None
        """
        # Try common CAPTCHA endpoints
        captcha_endpoints = [
            '/api/auth/captcha',
            '/api/captcha',
            '/api/auth/get-captcha',
            '/api/challenge',
            '/captcha/get',
        ]

        for endpoint in captcha_endpoints:
            try:
                self.log_debug(f"Trying CAPTCHA endpoint: {endpoint}")
                response = session.get(f"{base_url}{endpoint}", timeout=10)

                if response.status_code == 200:
                    data = response.json()
                    self.log_debug(
                        f"CAPTCHA endpoint response: {json.dumps(data, indent=2)[:200]}")

                    # Check if we got CAPTCHA data
                    if any(key in data for key in ['captchaImage', 'image', 'captchaUrl', 'imageUrl', 'challenge']):
                        print(f"[+] CAPTCHA fetched from: {endpoint}")
                        return {
                            'token': data.get('captchaToken') or data.get('token') or data.get('challenge_id'),
                            'image_url': data.get('captchaUrl') or data.get('imageUrl'),
                            'image_base64': data.get('captchaImage') or data.get('image'),
                            'type': data.get('captchaType', 'image'),
                        }
            except Exception as e:
                self.log_debug(f"Failed to fetch from {endpoint}: {e}")
                continue

        return None

    def image_to_ascii(self, image: Image.Image, width: int = 80) -> str:
        """
        Convert PIL Image to ASCII art

        Args:
            image: PIL Image object
            width: ASCII art width in characters

        Returns:
            ASCII art string
        """
        # ASCII characters from dark to light
        ascii_chars = ['@', '#', 'S', '%', '?',
                       '*', '+', ';', ':', ',', '.', ' ']

        # Resize image
        aspect_ratio = image.height / image.width
        # 0.55 compensates for char height
        height = int(width * aspect_ratio * 0.55)
        image = image.resize((width, height))

        # Convert to grayscale
        image = image.convert('L')

        # Convert pixels to ASCII
        ascii_art = []
        pixels = image.getdata()

        for i in range(0, len(pixels), width):
            row = pixels[i:i+width]
            ascii_row = ''.join(
                [ascii_chars[min(pixel // 25, 11)] for pixel in row])
            ascii_art.append(ascii_row)

        return '\n'.join(ascii_art)

    def download_captcha_image(self, session: requests.Session,
                               captcha_data: Dict) -> Optional[Image.Image]:
        """
        Download CAPTCHA image from URL or decode from base64

        Args:
            session: Requests session
            captcha_data: CAPTCHA data dict

        Returns:
            PIL Image or None
        """
        try:
            # Try base64 first
            if captcha_data.get('image_base64'):
                self.log_debug("Decoding CAPTCHA from base64")
                image_data = captcha_data['image_base64']

                # Remove data URI prefix if present
                if ',' in image_data:
                    image_data = image_data.split(',', 1)[1]

                image_bytes = base64.b64decode(image_data)
                return Image.open(io.BytesIO(image_bytes))

            # Try URL download
            elif captcha_data.get('image_url'):
                url = captcha_data['image_url']
                self.log_debug(f"Downloading CAPTCHA from URL: {url}")

                # Make absolute URL if relative
                if url.startswith('/'):
                    referer = session.headers.get('Referer', '')
                    if referer:
                        base_url = referer.split('/api')[0].split('/auth')[0]
                    else:
                        base_url = 'https://megallm.io'
                    url = base_url + url

                response = session.get(url, timeout=10)
                if response.status_code == 200:
                    self.log_debug("CAPTCHA image downloaded successfully")
                    return Image.open(io.BytesIO(response.content))
                else:
                    self.log_debug(
                        f"Failed to download: {response.status_code}")

        except Exception as e:
            self.log_debug(f"Error downloading CAPTCHA image: {e}")

        return None

    def save_captcha_image(self, image: Image.Image, email: str) -> str:
        """Save CAPTCHA image to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"captcha_{email.split('@')[0]}_{timestamp}.png"
        filepath = self.captcha_dir / filename

        image.save(filepath)
        print(f"[+] CAPTCHA image saved to: {filepath}")
        return str(filepath)

    def display_captcha(self, image: Image.Image, filepath: str) -> None:
        """Display CAPTCHA in console"""
        print(f"\n{'='*80}")
        print("🔐 CAPTCHA CHALLENGE DETECTED")
        print(f"{'='*80}\n")

        # Display ASCII art
        try:
            ascii_art = self.image_to_ascii(image, width=60)
            print("📸 CAPTCHA Image (ASCII):")
            print(f"\n{ascii_art}\n")
        except Exception as e:
            print(f"[-] Could not generate ASCII art: {e}")

        # Display file path
        print(f"{'─'*80}")
        print(f"💾 Full image saved to: {filepath}")
        print(f"   Open this file if ASCII art is unclear")
        print(f"{'─'*80}\n")

    def solve_captcha(self, session: requests.Session,
                      captcha_data: Dict,
                      email: str,
                      base_url: str) -> Optional[Dict]:
        """
        Interactive CAPTCHA solving

        Args:
            session: Requests session
            captcha_data: CAPTCHA data from API
            email: Email being registered
            base_url: Base URL for fetching CAPTCHA

        Returns:
            Dict with solution and token, or None
        """
        print(f"\n[!] CAPTCHA required for: {email}")
        print(f"    Message: {captcha_data.get('message')}")

        # Fetch CAPTCHA if needed
        if captcha_data.get('needs_fetch'):
            print(f"[*] Fetching CAPTCHA from server...")
            fetched_data = self.fetch_captcha(session, base_url)

            if fetched_data:
                # Merge fetched data with existing data
                captcha_data.update(fetched_data)
            else:
                print("[-] Could not fetch CAPTCHA from server")
                print("[-] Possible endpoints tried:")
                print("    - /api/auth/captcha")
                print("    - /api/captcha")
                print("    - /api/auth/get-captcha")
                print(
                    "\n[?] Try to register manually once to see CAPTCHA endpoint in browser DevTools")
                return None

        # Download and display CAPTCHA
        image = self.download_captcha_image(session, captcha_data)

        if not image:
            print("[-] Could not download CAPTCHA image")
            print(f"    Available data: {list(captcha_data.keys())}")
            return None

        # Save image
        filepath = self.save_captcha_image(image, email)

        # Display in console
        self.display_captcha(image, filepath)

        # Get user input
        print("🔤 Enter the CAPTCHA text shown above:")
        print("   Commands: 'skip' to skip, 'retry' to fetch new CAPTCHA")
        print(f"{'─'*80}")

        solution = input("CAPTCHA solution: ").strip()

        if solution.lower() in ['skip', '']:
            return None

        if solution.lower() == 'retry':
            return self.solve_captcha(session, {'needs_fetch': True}, email, base_url)

        return {
            'solution': solution,
            'token': captcha_data.get('token')
        }


class MegaLLMRegistrar:
    """Production-ready MegaLLM registrar with proxy support"""

    def __init__(self, config_file: str = "config.json", interactive: bool = False):
        """
        Initialize registrar with config file

        Args:
            config_file: Path to configuration JSON file
            interactive: Enable interactive configuration mode
        """
        if interactive:
            self.config = self.interactive_setup(config_file)
        else:
            self.config = self.load_config(config_file)

        self.base_url = "https://megallm.io"
        self.accounts_file = "accounts.json"
        self.proxy_api_url = self.config.get('proxy_api', {}).get('url')
        self.proxy_enabled = self.config.get(
            'proxy_api', {}).get('enabled', False)
        self.available_names = self.config.get('names', [])
        self.captcha_handler = CaptchaHandler()

    def interactive_setup(self, config_file: str) -> Dict:
        """Interactive configuration setup"""
        print(f"\n{'='*70}")
        print("🎉 Welcome to MegaLLM.io Registration Script!")
        print(f"{'='*70}\n")
        print("📢 Join our Telegram channel for AI news: https://t.me/AI3aEball\n")

        config = {
            "referral_code": "",
            "password": "",
            "proxy_api": {
                "enabled": False,
                "url": ""
            },
            "emails": [],
            "names": []
        }

        # Get referral code
        print("Step 1: Referral Code")
        print("-" * 70)
        config['referral_code'] = input("Enter your referral code: ").strip()

        # Get password
        print("\nStep 2: Password")
        print("-" * 70)
        config['password'] = input(
            "Enter password for all accounts (default: !123QWEasd): ").strip() or "!123QWEasd"

        # Get emails
        print("\nStep 3: Email Addresses")
        print("-" * 70)
        print("Enter email addresses (one per line, empty line to finish):")
        while True:
            email = input("Email: ").strip()
            if not email:
                break
            config['emails'].append(email)

        # Get names
        print("\nStep 4: Names Pool (for random selection)")
        print("-" * 70)
        print("Enter names (one per line, empty line to finish):")
        print("These names will be randomly assigned to accounts")
        while True:
            name = input("Name: ").strip()
            if not name:
                break
            config['names'].append(name)

        # If no names provided, use defaults
        if not config['names']:
            config['names'] = [
                "John Smith", "Jane Doe", "Michael Johnson", "Sarah Williams",
                "David Brown", "Emma Wilson", "James Taylor", "Olivia Anderson",
                "William Thomas", "Sophia Jackson", "Benjamin White", "Isabella Harris"
            ]

        # Proxy setup
        print("\nStep 5: Proxy API (Optional)")
        print("-" * 70)
        use_proxy = input(
            "Use proxy API for IP rotation? (yes/no): ").strip().lower()
        if use_proxy in ['yes', 'y']:
            config['proxy_api']['enabled'] = True
            config['proxy_api']['url'] = input("Enter proxy API URL: ").strip()

        # Save config
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)

        print(f"\n✅ Configuration saved to {config_file}")
        print("📢 Don't forget to join: https://t.me/AI3aEball\n")

        return config

    def load_config(self, config_file: str) -> Dict:
        """Load configuration from JSON file"""
        if not os.path.exists(config_file):
            print(f"❌ Config file not found: {config_file}")
            print(f"   Run with --setup flag for interactive configuration")
            print(f"   Or create {config_file} with your settings\n")
            print("📢 Join our Telegram: https://t.me/AI3aEball for updates!")
            exit(1)

        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)

            # Validate config
            if config.get('referral_code') == 'YOUR_REFERRAL_CODE' or not config.get('referral_code'):
                print("⚠️  Warning: Please update referral_code in config.json")

            if not config.get('emails'):
                print("❌ No emails configured in config.json")
                exit(1)

            return config
        except Exception as e:
            print(f"❌ Error loading config: {e}")
            exit(1)

    def get_random_name(self) -> str:
        """Get random name from available names pool"""
        if not self.available_names:
            return f"User {random.randint(1000, 9999)}"
        return random.choice(self.available_names)

    def get_proxy(self) -> Optional[Dict]:
        """
        Get new proxy from proxy API

        Returns:
            Dict with proxy settings or None
        """
        if not self.proxy_enabled or not self.proxy_api_url:
            return None

        try:
            print(f"[*] Requesting new proxy from API...")
            response = requests.get(self.proxy_api_url, timeout=10)

            if response.status_code == 200:
                proxy_data = response.json()
                proxy_string = proxy_data.get('proxy', '')

                if proxy_string:
                    # Format: http://user:pass@ip:port or http://ip:port
                    proxies = {
                        'http': proxy_string,
                        'https': proxy_string
                    }
                    print(f"[+] Proxy obtained: {proxy_string.split('@')[-1]}")
                    return proxies

            print(f"[-] Failed to get proxy: {response.status_code}")
            return None

        except Exception as e:
            print(f"[-] Proxy API error: {e}")
            return None

    def create_session(self, use_proxy: bool = True) -> requests.Session:
        """
        Create new session with optional proxy

        Args:
            use_proxy: Whether to use proxy if enabled

        Returns:
            Configured requests.Session
        """
        session = requests.Session()
        session.verify = False

        # Set proxy if enabled
        if use_proxy and self.proxy_enabled:
            proxies = self.get_proxy()
            if proxies:
                session.proxies.update(proxies)

        # Set headers
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'Content-Type': 'application/json',
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache',
        })

        # Suppress SSL warnings
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

        return session

    def register_account(self, email: str, password: str, name: str,
                             referral_code: Optional[str] = None,
                             max_captcha_retries: int = 3) -> Dict:
            """
            Register a new account with CAPTCHA handling
            """
            print(f"\n{'='*70}")
            print(f"[*] Registering: {email}")
            if referral_code:
                print(f"    Referral: {referral_code}")
            print(f"{'='*70}\n")

            # Create new session (with new proxy if enabled)
            session = self.create_session(use_proxy=True)

            # CAPTCHA retry loop
            captcha_attempts = 0

            while captcha_attempts <= max_captcha_retries:
                try:
                    # Step 1: Load homepage
                    if captcha_attempts == 0:
                        print(f"[*] Loading homepage...")
                        response = session.get(f"{self.base_url}/", timeout=10)
                        print(f"[+] Homepage loaded: {response.status_code}")

                    # Step 2: Update headers for signup
                    session.headers.update({
                        'Origin': self.base_url,
                        'Referer': f'{self.base_url}/auth/signup',
                        'Sec-Fetch-Dest': 'empty',
                        'Sec-Fetch-Mode': 'cors',
                        'Sec-Fetch-Site': 'same-origin',
                    })

                    # Step 3: Prepare payload
                    payload = {
                        "email": email,
                        "password": password,
                        "name": name,
                    }

                    if referral_code:
                        payload["referralCode"] = referral_code

                    # Step 4: Send registration request
                    print(f"[*] Sending registration request...")
                    response = session.post(
                        f"{self.base_url}/api/auth/signup",
                        json=payload,
                        timeout=10
                    )

                    print(f"    Status: {response.status_code}")

                    # Step 5: Check for CAPTCHA
                    captcha_data = self.captcha_handler.detect_captcha(
                        response)

                    if captcha_data and captcha_data.get('required'):
                        captcha_attempts += 1
                        print(
                            f"\n[!] CAPTCHA detected (attempt {captcha_attempts}/{max_captcha_retries})")

                        if captcha_attempts > max_captcha_retries:
                            return {
                                "success": False,
                                "error": "Maximum CAPTCHA attempts exceeded",
                                "email": email
                            }

                        # Solve CAPTCHA
                        captcha_result = self.captcha_handler.solve_captcha(
                            session, captcha_data, email, self.base_url
                        )

                        if not captcha_result:
                            return {
                                "success": False,
                                "error": "CAPTCHA solving cancelled by user",
                                "email": email
                            }

                        # Add CAPTCHA to payload
                        if captcha_result.get('token'):
                            payload["captchaToken"] = captcha_result['token']
                        payload["captcha"] = captcha_result['solution']
                        payload["captchaSolution"] = captcha_result['solution']

                        print(
                            f"\n[*] Retrying registration with CAPTCHA solution...")

                        # Retry registration with CAPTCHA
                        response = session.post(
                            f"{self.base_url}/api/auth/signup",
                            json=payload,
                            timeout=10
                        )

                        print(f"    Status: {response.status_code}")

                        # Check if still needs CAPTCHA
                        if response.status_code == 400:
                            retry_check = self.captcha_handler.detect_captcha(
                                response)
                            if retry_check and retry_check.get('required'):
                                print(
                                    "[-] CAPTCHA solution incorrect, retrying...")
                                continue

                    # Step 6: Handle successful registration
                    if response.status_code == 200:
                        if not response.text.strip():
                            return {
                                "success": False,
                                "error": "Empty response from server",
                                "email": email
                            }

                        try:
                            result_data = response.json()
                        except json.JSONDecodeError as e:
                            return {
                                "success": False,
                                "error": f"Invalid JSON: {str(e)}",
                                "email": email
                            }

                        print(f"[+] Registration successful!")
                        print(
                            f"    Message: {result_data.get('message', 'N/A')}")

                        return {
                            "success": True,
                            "email": email,
                            "password": password,
                            "name": name,
                            "message": result_data.get('message'),
                            "session": session,
                            "needs_verification": True
                        }
                    else:
                        return {
                            "success": False,
                            "error": f"Status {response.status_code}: {response.text[:200]}",
                            "email": email
                        }

                except Exception as e:
                    print(f"[-] Error: {e}")
                    import traceback
                    traceback.print_exc()
                    return {
                        "success": False,
                        "error": str(e),
                        "email": email
                    }

            # Should not reach here
            return {
                "success": False,
                "error": "Registration failed after retries",
                "email": email
            }

    def verify_email(self, email: str, otp: str, password: str,
                     session: Optional[requests.Session] = None) -> Dict:
        """
        Verify email with OTP code

        Args:
            email: Email address
            otp: OTP code from email
            password: Account password
            session: Existing session (optional, will create new if None)

        Returns:
            Dict with verification result
        """
        print(f"\n{'='*70}")
        print(f"[*] Verifying: {email}")
        print(f"    OTP: {otp}")
        print(f"{'='*70}\n")

        # Use existing session or create new one
        if session is None:
            session = self.create_session(use_proxy=False)

        try:
            # Step 1: Verify OTP
            print(f"[*] Sending OTP verification...")
            session.headers.update({
                'Referer': f'{self.base_url}/auth/verify',
            })

            response = session.post(
                f"{self.base_url}/api/auth/verify",
                json={"email": email, "otp": otp},
                timeout=10
            )

            print(f"    Status: {response.status_code}")

            if response.status_code != 200:
                return {
                    "success": False,
                    "error": f"Verification failed: {response.text[:200]}"
                }

            result = response.json()
            print(f"[+] Email verified!")
            print(f"    User ID: {result.get('userId', 'N/A')}")
            api_key = result.get('apiKey', 'N/A')
            print(
                f"    API Key: {api_key[:40]}..." if api_key != 'N/A' else "    API Key: N/A")

            # Step 2: Get CSRF token
            print(f"\n[*] Getting CSRF token...")
            csrf_response = session.get(
                f"{self.base_url}/api/auth/csrf", timeout=10)
            csrf_token = csrf_response.json().get(
                'csrfToken', '') if csrf_response.status_code == 200 else ''

            # Step 3: Login
            print(f"[*] Logging in...")
            session.headers.update({
                'Content-Type': 'application/x-www-form-urlencoded',
            })

            login_data = {
                "email": email,
                "password": password,
                "redirect": "false",
                "csrfToken": csrf_token,
                "callbackUrl": f"{self.base_url}/auth/verify",
                "json": "true"
            }

            session.post(f"{self.base_url}/api/auth/callback/credentials",
                         data=login_data, timeout=10)

            # Step 4: Get session
            print(f"[*] Establishing session...")
            session.headers.update({
                'Content-Type': 'application/json',
            })
            session_response = session.get(
                f"{self.base_url}/api/auth/session", timeout=10)

            session_data = None
            if session_response.status_code == 200:
                session_data = session_response.json()
                user = session_data.get('user', {})
                print(f"[+] Session established!")
                print(
                    f"    Session Token: {user.get('sessionToken', 'N/A')[:30]}...")

            # Save account
            self.save_account({
                "email": email,
                "password": password,
                "name": result.get('name', ''),
                "verified": True,
                "userId": result.get('userId'),
                "apiKey": result.get('apiKey'),
                "sessionToken": session_data.get('user', {}).get('sessionToken') if session_data else None,
                "created_at": datetime.now().isoformat(),
                "verified_at": datetime.now().isoformat()
            })

            return {
                "success": True,
                "verified": True,
                "userId": result.get('userId'),
                "apiKey": result.get('apiKey'),
                "sessionToken": session_data.get('user', {}).get('sessionToken') if session_data else None
            }

        except Exception as e:
            print(f"[-] Error: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def save_account(self, account_data: Dict) -> None:
        """Save account data to JSON file"""
        accounts = []
        if os.path.exists(self.accounts_file):
            try:
                with open(self.accounts_file, 'r', encoding='utf-8') as f:
                    accounts = json.load(f)
            except:
                accounts = []

        accounts.append(account_data)

        with open(self.accounts_file, 'w', encoding='utf-8') as f:
            json.dump(accounts, f, indent=2, ensure_ascii=False)

        print(f"[+] Account saved to {self.accounts_file}")

    def run(self):
        """Run the registration process"""
        emails = self.config.get('emails', [])
        password = self.config.get('password', '!123QWEasd')
        referral_code = self.config.get('referral_code')

        # Validate referral code
        if referral_code == 'YOUR_REFERRAL_CODE' or not referral_code:
            print("\n❌ ERROR: Please update referral_code in config.json")
            print(
                "   Open config.json and replace 'YOUR_REFERRAL_CODE' with your actual code")
            print("\n📢 Join our Telegram channel: https://t.me/AI3aEball\n")
            return

        print(f"\n{'🚀 '*35}")
        print(f"MegaLLM.io Registration Script")
        print(f"{'🚀 '*35}\n")
        print("📢 Telegram Channel: https://t.me/AI3aEball")
        print("   Stay updated with latest AI news and tools!\n")

        print(f"📋 Configuration:")
        print(f"   Accounts: {len(emails)}")
        print(f"   Referral Code: {referral_code}")
        print(f"   Password: {password}")
        print(
            f"   Proxy: {'Enabled ✅' if self.proxy_enabled else 'Disabled (works without proxy too!)'}")
        print(
            f"   Names Pool: {len(self.available_names)} names (random selection)")
        print()

        response = input(
            "Continue with registration? (yes/no): ").strip().lower()
        if response not in ['yes', 'y']:
            print("\n📢 Visit us: https://t.me/AI3aEball")
            print("Cancelled.")
            return

        successful_registrations = 0
        successful_verifications = 0
        failed = 0

        for i, email in enumerate(emails, 1):
            # Get random name from pool
            name = self.get_random_name()

            print(f"\n{'#'*70}")
            print(f"Account {i}/{len(emails)}")
            print(f"{'#'*70}")

            # Register
            result = self.register_account(
                email, password, name, referral_code)

            if not result.get('success'):
                print(f"\n❌ Registration failed: {result.get('error')}")
                failed += 1

                response = input(
                    "\nContinue with next account? (yes/no): ").strip().lower()
                if response not in ['yes', 'y']:
                    break
                continue

            successful_registrations += 1
            print(f"\n✅ Registration successful!")
            print(f"   Check your email for OTP code")

            # Get OTP
            print(f"\n{'─'*70}")
            print(f"📧 Email: {email}")
            print(f"   Enter the OTP code from your email")
            print(f"{'─'*70}")

            otp = input("OTP code (or 'skip'): ").strip()

            if otp.lower() == 'skip':
                print(f"⏭️  Skipping verification")
                continue

            # Verify
            verify_result = self.verify_email(
                email, otp, password, result.get('session'))

            if verify_result.get('success'):
                successful_verifications += 1
                print(f"\n✅ Verification successful!")
                api_key = verify_result.get('apiKey', 'N/A')
                print(f"   API Key: {api_key[:50]}...")
            else:
                print(f"\n❌ Verification failed: {verify_result.get('error')}")

            # Delay before next account
            if i < len(emails):
                print(f"\n⏳ Waiting 3 seconds...")
                time.sleep(3)

        # Summary
        print(f"\n\n{'='*70}")
        print("📊 Summary")
        print(f"{'='*70}")
        print(f"Total: {len(emails)}")
        print(f"Registered: {successful_registrations} ✅")
        print(f"Verified: {successful_verifications} ✅")
        print(f"Failed: {failed} ❌")
        print(f"\nData saved to: {self.accounts_file}")
        print(f"{'='*70}")
        print("\n🎉 Registration Complete!")
        print("📢 Join our Telegram: https://t.me/AI3aEball")
        print("   Get latest AI tools, news, and tips!\n")


def main():
    """Main entry point"""
    import sys

    # Print banner
    print("\n" + "="*70)
    print("  🤖 MegaLLM.io Account Registration Script")
    print("  📢 Telegram: https://t.me/AI3aEball - Join for AI updates!")
    print("="*70)

    if len(sys.argv) > 1:
        if sys.argv[1] == '--setup':
            # Interactive setup mode
            print("\n🎯 Interactive Setup Mode")
            registrar = MegaLLMRegistrar(interactive=True)
            print("\n✅ Setup complete! Now run: python register.py")
            print("📢 Join us: https://t.me/AI3aEball\n")
            return

        elif sys.argv[1] == 'verify':
            # Verify mode
            if len(sys.argv) < 5:
                print("\nUsage: python register.py verify <email> <otp> <password>")
                print("\n📢 Join our channel: https://t.me/AI3aEball\n")
                return

            email = sys.argv[2]
            otp = sys.argv[3]
            password = sys.argv[4]

            registrar = MegaLLMRegistrar()
            result = registrar.verify_email(email, otp, password)

            if result['success']:
                print("\n✅ Verification successful!")
                print("📢 Don't forget: https://t.me/AI3aEball\n")
            else:
                print(f"\n❌ Verification failed: {result.get('error')}")
                print("📢 Need help? Join: https://t.me/AI3aEball\n")

        elif sys.argv[1] in ['--help', '-h', 'help']:
            # Help mode
            print("\n📖 Usage:")
            print("  python register.py              - Start registration")
            print("  python register.py --setup      - Interactive configuration")
            print("  python register.py verify <email> <otp> <password>")
            print("                                  - Verify account later")
            print("  python register.py --help       - Show this help")
            print("\n📢 Telegram Channel: https://t.me/AI3aEball")
            print("   Join for latest AI tools, news, and updates!\n")
            return
    else:
        # Normal registration mode
        registrar = MegaLLMRegistrar()
        registrar.run()


if __name__ == "__main__":
    main()
