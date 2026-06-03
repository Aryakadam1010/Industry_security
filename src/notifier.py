import os
import urllib.request
import urllib.parse
from urllib.error import HTTPError
from dotenv import load_dotenv

# Force Python to read the fresh .env file, completely ignoring the Mac cache
load_dotenv(override=True)

class TelegramNotifier:
    def __init__(self):
        # 🧹 The Fix: .strip() cleans off any invisible spaces or newlines from your Mac!
        raw_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.token = raw_token.strip() if raw_token else None
        
        raw_chat_id = os.getenv("TELEGRAM_CHAT_ID")
        self.chat_id = raw_chat_id.strip() if raw_chat_id else None
        
        # Debug prints to verify the sanitized keys
        print(f"🕵️ DEBUG: Cleaned Token -> '{self.token}'")
        print(f"🕵️ DEBUG: Cleaned Chat ID -> '{self.chat_id}'")
        
    def send_safety_alert(self, violation_details):
        """
        Sends an instant, beautifully formatted markdown alert message to the supervisor.
        """
        if not self.token or not self.chat_id:
            print("⚠️ Notifier Warning: Telegram credentials missing in .env file. Skipping alert.")
            return False

        # Format a professional markdown alert message
        message = (
            "🚨 *SAFETY COMPLIANCE BREACH DETECTED* 🚨\n\n"
            f"👤 *Worker:* Unknown Employee\n"
            f"⚠️ *Infraction:* {violation_details}\n"
            f"📍 *Location:* Main CCTV Feed Camera 0\n"
            f"🛠️ *Action Required:* Please dispatch an on-site supervisor immediately."
        )

        # URL-encode the text to handle spaces and special emojis securely
        encoded_message = urllib.parse.quote(message)
        url = f"https://api.telegram.org/bot{self.token}/sendMessage?chat_id={self.chat_id}&text={encoded_message}&parse_mode=Markdown"

        try:
            # Send an HTTP GET request to Telegram's servers natively
            with urllib.request.urlopen(url, timeout=5) as response:
                if response.status == 200:
                    print("📲 Instant Telegram safety alert dispatched to supervisor!")
                    return True
        except HTTPError as e:
            print(f"❌ Failed to dispatch Telegram notification: HTTP Error {e.code}: {e.reason}")
            # If Telegram rejects it, print exactly what Telegram's server says is wrong
            error_body = e.read().decode('utf-8')
            print(f"🕵️ Telegram Reason: {error_body}")
            return False
        except Exception as e:
            print(f"❌ Failed to dispatch Telegram notification: {e}")
            return False