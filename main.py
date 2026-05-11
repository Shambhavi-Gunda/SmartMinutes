from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq
import json
import os
import re
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")   # shambhavii2510@gmail.com (sender)
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_TO = os.getenv("EMAIL_TO")             # shambhavi.gunda@gmail.com (recipient)


class TranscriptRequest(BaseModel):
    transcript: str
    post_to_slack: bool = True


@app.get("/")
def root():
    return {"status": "MeetingBot backend is running ✅"}


@app.post("/extract")
async def extract_action_items(request: TranscriptRequest):

    if not GROQ_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="GROQ_API_KEY not set in .env"
        )

    client = Groq(api_key=GROQ_API_KEY)

    prompt = f"""
You are an expert meeting analyst.

Extract all action items from this meeting transcript.

Return ONLY valid JSON — no explanation, no markdown, no code fences.

Use this exact format:
{{
  "meeting_summary": "One sentence summary",
  "action_items": [
    {{
      "task": "Task description",
      "owner": "Owner name",
      "deadline": "Deadline",
      "priority": "High"
    }}
  ]
}}

Priority must be exactly one of: High, Medium, Low

Transcript:
{request.transcript}
"""

    try:
        message = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Groq API error: {str(e)}"
        )

    raw = message.choices[0].message.content.strip()
    print("=== RAW LLM RESPONSE ===")
    print(raw)
    print("========================")

    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    raw = raw.strip()

    try:
        result = json.loads(raw)
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not parse response as JSON. Error: {str(e)}. Raw: {raw[:300]}"
        )

    if request.post_to_slack:
        email_status = send_email(result)
        result["email_sent"] = email_status

    return result


def send_email(data: dict) -> bool:

    if not EMAIL_ADDRESS or not EMAIL_PASSWORD or not EMAIL_TO:
        print("⚠️  Email credentials missing in .env — skipping email.")
        return False

    items = data.get("action_items", [])
    summary = data.get("meeting_summary", "No summary available.")

    body = f"Meeting Summary:\n{summary}\n\nAction Items:\n\n"

    for i, item in enumerate(items, 1):
        body += (
            f"{i}. {item.get('task', 'N/A')}\n"
            f"   Owner:    {item.get('owner', 'N/A')}\n"
            f"   Deadline: {item.get('deadline', 'N/A')}\n"
            f"   Priority: {item.get('priority', 'N/A')}\n\n"
        )

    msg = MIMEText(body)
    msg["Subject"] = "📋 Meeting Action Items — MeetingBot"
    msg["From"] = EMAIL_ADDRESS  # shambhavii2510@gmail.com
    msg["To"] = EMAIL_TO         # shambhavi.gunda@gmail.com

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
            print("✅ Email sent successfully.")
            return True
    except smtplib.SMTPAuthenticationError:
        print("❌ Email failed: Gmail authentication error. Check your App Password in .env.")
        return False
    except Exception as e:
        print(f"❌ Email failed: {str(e)}")
        return False