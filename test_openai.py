from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
resp = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "system", "content": "You are a mood detector. Reply only with: Happy, Sad, Angry, Excited, Neutral"},
        {"role": "user", "content": "I am sad today"}
    ]
)
print("Mood detected:", resp.choices[0].message.content)
