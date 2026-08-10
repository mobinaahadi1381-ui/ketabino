@echo off
REM ==================== کتابینو - اسکریپت راه‌اندازی (Windows) ====================

echo 🚀 شروع راه‌اندازی کتابینو...
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python نصب نیست!
    pause
    exit /b 1
)

echo ✅ نسخه Python:
python --version

REM Create virtual environment
if not exist ".venv" (
    echo 📦 ایجاد محیط مجازی...
    python -m venv .venv
)

REM Activate virtual environment
echo 🔄 فعال‌سازی محیط مجازی...
call .venv\Scripts\activate.bat

REM Install dependencies
echo 📥 نصب وابستگی‌ها...
pip install -q -r requirements.txt

REM Seed database
echo 📊 بارگذاری داده‌های اولیه...
cd backend
python seed.py
cd ..

echo.
echo ✅ همه چیز آماده است!
echo.
echo 📖 برای اجرای Backend:
echo    cd backend
echo    uvicorn main:app --reload --host 0.0.0.0 --port 8000
echo.
echo 🌐 سپس فایل frontend\index.html را در مرورگر باز کنید
echo.
echo 🔐 اطلاعات ورود مدیر:
echo    ایمیل: admin@ketabino.local
echo    رمز: Admin123!
echo.

pause
