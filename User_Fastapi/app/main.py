from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.core.database import Base, engine
from app.modules.user.routes import user_routes, profile_routes
from app.core.logging_config import *
import logging
import os
from dotenv import load_dotenv


# -------------------------------
# 🔧 Load environment variables
# -------------------------------
# Absolute path to: app/environment/.env
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, "environment", ".env")

# if os.path.exists(ENV_PATH):
    # load_dotenv(dotenv_path=ENV_PATH)
    # print(f"✅ Loaded .env from: {ENV_PATH}")
# else:
    # print(f"⚠️  .env file not found at: {ENV_PATH}")


# -------------------------------
# 🗄️ Database Initialization
# -------------------------------
Base.metadata.create_all(bind=engine)


# -------------------------------
# 🚀 FastAPI App
# -------------------------------
app = FastAPI(title="User Module App")


# -------------------------------
# 🔌 Routers
# -------------------------------
app.include_router(user_routes.router)
app.include_router(profile_routes.router)


# -------------------------------
# 🪵 Logging
# -------------------------------
logger = logging.getLogger(__name__)
logger.info("Starting FastAPI application...")


# -------------------------------
# 📁 Static Files
# -------------------------------
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Ensure upload folder exists
os.makedirs("app/static/profile_pictures", exist_ok=True)
