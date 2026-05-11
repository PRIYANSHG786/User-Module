# FastAPI Project

This project is a FastAPI-based web application with structured modules, database support using SQLAlchemy, and migrations handled via Alembic.

## 📌 Project Structure
```
fast_root/
app/
   -main.py
   -__init__.py
core/
   -__init__.py
   -config.py
   -database.py
   -security.py
   -logging_config.py
api/
   -__init__.py
   -deps.py
   -router.py
   
modules/
    -user/
        -__init__.py
        -models/
            -user_model.py
            -profile_model.py
            -__init__.py
            -address_model.py
        -schemas.py/
                -__init__.py
                -user_schema.py
                -profile_schema.py
        -tests.py/
             -test_user_routes.py
             -test_user_services.py
        -crud/
            -__init__.py
            -user_crud.py
            -profile_crud.py
        -services/
              -__init__.py
              -user_service.py
              -auth_service.py
        -routes/
                -user_routes.py
                -__init__.py
                -profile_routes.py
        -dependencies.py
        -constants.py
    -__init__.py
shared/
    -__init__.py
    -exceptions/
         -__init__.py
         -custom_exceptions.py
    -utils/
         -__init__.py
         -string_utils.py
         -date_utils.py
         -files_utils.py
         -email_utils.py
    -constants/
         -__init__.py
         -app_constants.py
         -error_messages.py
    -helpers/
         -__init.py
         -response_builder.py
         -validators.py
environment/
    -.env
    -.env.example
logs/
static/
templates/


## 🚀 Getting Started

### 1️⃣ Create & Activate Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 3️⃣ Setup Database
Update database URL inside `app/core/config.py`

Run migrations:
```bash
alembic upgrade head
```

### 4️⃣ Run Server
```bash
uvicorn app.main:app --reload
```

Now open API docs in browser:
```
http://127.0.0.1:8000/docs
http://127.0.0.1:8000/redoc
```

## ✅ Features
- Modular FastAPI architecture
- JWT Authentication & Authorization
- Alembic Database migrations
- Logging & Config management
- Scalable service-layer structure
- it includes validators 
- it also includes delete account button
- it also includes user profile option with profilepicture
- users can update their details
- it also includes pagination features , search users by email
- admin features


## 🗄 Migrations
Create new migration:
```bash
alembic revision --autogenerate -m "message"
```
Apply migration:
```bash
alembic upgrade head
```

## 📬 Contact
For any issues, feel free to reach out!
