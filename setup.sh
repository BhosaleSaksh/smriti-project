#!/bin/bash
# ═══════════════════════════════════════════════════════
#  Smriti – Setup Script (Linux)
# ═══════════════════════════════════════════════════════
set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Smriti Cognitive Screening App – Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 1. Create virtual environment
if [ ! -d "venv" ]; then
    echo "[1/4] Creating Python virtual environment..."
    python3 -m venv venv
fi

# 2. Activate and install
echo "[2/4] Installing dependencies..."
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q

# 3. Init database
echo "[3/4] Initialising database..."
python3 -c "from app import app, db
with app.app_context():
    db.create_all()
    print('  ✓ Database tables created → instance/smriti.db')
"

# 4. Done
echo "[4/4] Setup complete!"
echo ""
echo "  Run the app:  source venv/bin/activate && python app.py"
echo "  Then visit:   http://localhost:5000"
echo ""
