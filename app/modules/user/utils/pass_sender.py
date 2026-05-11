import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import HTTPException
from dotenv import load_dotenv

# ---------------------------
# Load environment variables
# ---------------------------
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(CURRENT_DIR, "..", "..", "..", "environment", ".env")
ENV_PATH = os.path.normpath(ENV_PATH)
load_dotenv(dotenv_path=ENV_PATH)

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
APP_NAME = os.getenv("APP_NAME", "FastAPI App")

# ---------------------------
# Send Password Reset Email
# ---------------------------
def send_reset_password_email(to_email: str, reset_url: str):
    """
    Sends a password reset email to the user.
    """
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        raise HTTPException(
            status_code=500,
            detail="Email credentials not configured. Check .env file."
        )

    subject = f"Reset Your Password - {APP_NAME}"
    body = f"""
    <html>
    <body>
        <h2>Password Reset Request</h2>
        <p>You requested to reset your password for {APP_NAME}.</p>
        <p>Click the link below to set a new password:</p>
        <p><a href="{reset_url}">Reset Password</a></p>
        <p>If you did not request this, please ignore this email.</p>
        <p>This link expires in 1 hour.</p>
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
            print(f"✅ Password reset email sent to {to_email}")
    except Exception as e:
        print(f"❌ Error sending password reset email: {e}")
        raise HTTPException(status_code=500, detail=f"Email sending failed: {e}")


# ---------------------------
# Test email manually
# ---------------------------
if __name__ == "__main__":
    test_email = "yourtestemail@gmail.com"
    test_url = "http://localhost:8000/users/reset-password?token=test123"
    send_reset_password_email(test_email, test_url)