import json
import os
from urllib.request import Request, urlopen


class TelegramNotifier:

    def __init__(self):
        self.token = os.getenv("QUANTFORGE_TELEGRAM_TOKEN")
        self.chat_id = os.getenv("QUANTFORGE_TELEGRAM_CHAT_ID")

        if not self.token or not self.chat_id:
            raise RuntimeError("Telegram credentials are missing.")

    def send_message(self, message):
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"

        payload = {
            "chat_id": self.chat_id,
            "text": message
        }

        request = Request(
            url,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"}
        )

        with urlopen(request, timeout=20) as response:
            result = json.loads(response.read())

        if not result.get("ok"):
            raise RuntimeError("Telegram rejected the message.")

        return result

    def send_test(self):
        return self.send_message(
            "QuantForge connected!\n\n"
            "Telegram notification system is operational."
        )


if __name__ == "__main__":
    bot = TelegramNotifier()
    bot.send_test()
    print("SUCCESS: Telegram test message sent.")
