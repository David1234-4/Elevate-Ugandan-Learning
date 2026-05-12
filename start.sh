#!/bin/bash
echo "============================================"
echo " ELEVATE Learning Platform - Quick Start"
echo "============================================"

python3 -m venv venv
source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Applying migrations..."
python manage.py migrate

echo "Seeding sample data..."
python manage.py seed_data

echo ""
echo "✅ Setup complete!"
echo "🌐 Starting server at http://127.0.0.1:8000"
echo ""
echo "Default accounts:"
echo "  Admin:   admin@elevate.co.ug   / Admin@1234"
echo "  Teacher: teacher@elevate.co.ug / Teacher@1234"
echo "  Student: student@elevate.co.ug / Student@1234"
echo ""

python manage.py runserver
