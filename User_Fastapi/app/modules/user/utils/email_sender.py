import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import HTTPException
from dotenv import load_dotenv

# ✅ Compute absolute path to .env (3 levels up)
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(CURRENT_DIR, "..", "..", "..", "environment", ".env")
ENV_PATH = os.path.normpath(ENV_PATH)  # Normalize path

print(f"🔍 Loading .env from: {ENV_PATH}")  # Debug print

# ✅ Load .env explicitly
load_dotenv(dotenv_path=ENV_PATH)

# ✅ Print loaded environment values for debugging
print("🔧 DEBUG ENVIRONMENT VARIABLES:")
print("SMTP_SERVER:", os.getenv("SMTP_SERVER"))
print("SENDER_EMAIL:", os.getenv("SENDER_EMAIL"))
print("SENDER_PASSWORD:", os.getenv("SENDER_PASSWORD"))
print("APP_NAME:", os.getenv("APP_NAME"))

# ---------------------------
# 🔧 Config
# ---------------------------
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
APP_NAME = os.getenv("APP_NAME", "FastAPI App")

# ---------------------------
# ✉️ Send Verification Email
# ---------------------------
def send_verification_email(to_email: str, verification_url: str):
    """Sends an account verification email."""

    if not SENDER_EMAIL or not SENDER_PASSWORD:
        raise HTTPException(
            status_code=500,
            detail="Email credentials not configured. Check .env file."
        )

    subject = f"Verify your email address - {APP_NAME}"
    body = f"""
    <html>
    <body>
        <h2>Welcome to {APP_NAME}!</h2>
        <p>Click the link to verify your email:</p>
        <p><a href="{verification_url}">Verify Email</a></p>
        <p>This link expires in 24 hours.</p>
    </body>
    </html>
    """

    msg = MIMEMultipart()
    msg["From"] = f"{APP_NAME} <{SENDER_EMAIL}>"
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html"))

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
            print(f"✅ Email sent to {to_email}")
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        raise HTTPException(status_code=500, detail=f"Email sending failed: {e}")


# ✅ Test manually
if __name__ == "__main__":
    print("🚀 Testing email sending...")
    send_verification_email("yourtestemail@gmail.com", "http://localhost:8000/test")
