# scripts/promote_user.py

import sys
import os

# Add app to PYTHONPATH for imports to work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.database import SessionLocal
from app.modules.user.models.user_model import User

def promote_to_admin(username: str):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == "PriyanshG786").first()
        if not user:
            print(f"❌ User '{"PriyanshG786"}' not found.")
            return
        if user.role == "admin":
            print(f"⚠️  User '{"PriyanshG786"}' is already an admin.")
            return
        user.role = "admin"
        db.commit()
        print(f"✅ User '{"PriyanshG786"}' promoted to admin.")
    except Exception as e:
        print(f"❌ Error promoting user: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/promote_user.py <username>")
    else:
        promote_to_admin(sys.argv[1])
