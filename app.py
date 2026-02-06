from selenium.webdriver.common.keys import Keys
from openai import OpenAI
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
import os


load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


options = Options()
options.add_argument("--user-data-dir=./chrome-data")
options.add_argument("--start-maximized")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

driver.get("https://web.whatsapp.com")

print("Waiting for WhatsApp Web...")
time.sleep(20)  # QR scan time (first run)

print("Bot is running 🤖")

last_message = ""

def get_ai_reply(user_message):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a friendly, short, human-like WhatsApp auto-reply bot."},
                {"role": "user", "content": user_message}
            ],
            max_tokens=60
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print("OpenAI error:", e)
        return "I will get back to you shortly."


while True:
    try:
        # Incoming messages (left-aligned)
        messages = driver.find_elements(
            By.XPATH,
            "//div[contains(@class,'message-in')]//span[@dir='ltr']"
        )

        if messages:
            current_message = messages[-1].text

            if current_message and current_message != last_message:
                print("New message:", current_message)
                ai_reply = get_ai_reply(current_message)
                print("AI reply:", ai_reply)


                # Type reply
                input_box = driver.find_element(
                      By.XPATH,
                        "//div[@contenteditable='true' and @data-tab='10']"
                      )
                
               
                input_box.click()
                ai_reply = get_ai_reply(current_message)
                print("AI reply:", ai_reply)
                input_box.send_keys(ai_reply)

                # Send message
                input_box.send_keys(Keys.ENTER)



                last_message = current_message
                print("Replied ✅")

        time.sleep(5)

    except Exception as e:
        print("Error:", e)
        time.sleep(5)

