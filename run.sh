#!/bin/bash

# ==================== کتابینو - اسکریپت راه‌اندازی ====================

echo "🚀 شروع راه‌اندازی کتابینو..."
echo ""

# Check Python version
python_version=$(python --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1)
if [ "$python_version" -lt 3 ]; then
    echo "❌ Python 3.9 یا بالاتر مورد نیاز است"
    exit 1
fi

echo "✅ نسخه Python: $(python --version 2>&1)"

# Create virtual environment if not exists
if [ ! -d ".venv" ]; then
    echo "📦 ایجاد محیط مجازی..."
    python -m venv .venv
fi

# Activate virtual environment
echo "🔄 فعال‌سازی محیط مجازی..."
source .venv/bin/activate

# Install dependencies
echo "📥 نصب وابستگی‌ها..."
pip install -q -r requirements.txt

# Seed database
echo "📊 بارگذاری داده‌های اولیه..."
cd backend
python seed.py
cd ..

echo ""
echo "✅ همه چیز آماده است!"
echo ""
echo "📖 برای اجرای Backend:"
echo "   cd backend"
echo "   uvicorn main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "🌐 سپس فایل frontend/index.html را در مرورگر باز کنید"
echo ""
echo "🔐 اطلاعات ورود مدیر:"
echo "   ایمیل: admin@ketabino.local"
echo "   رمز: Admin123!"
echo ""
