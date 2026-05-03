import os
import subprocess
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load secrets from the .env file
load_dotenv()

# 2. Setup Groq Client using environment variables
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY") 
)

def send_macos_notification(title, message):
    """Triggers a native macOS pop-up notification."""
    safe_message = message.replace('"', '\\"')
    safe_title = title.replace('"', '\\"')
    apple_script = f'display notification "{safe_message}" with title "{safe_title}" subtitle "Groq AI Agent"'
    subprocess.run(['osascript', '-e', apple_script])

def get_preparation_advice(event_name, event_time):
    """Uses Groq to generate lightning-fast preparation advice."""
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant. Give concise, 2-sentence preparation advice for calendar events."
                },
                {
                    "role": "user",
                    "content": f"I have an event: {event_name} at {event_time}. How should I prepare?",
                }
            ],
            model="llama-3.3-70b-versatile",
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"AI Error: {str(e)}"