#!/usr/bin/env bash
set -e
echo "========================================"
echo "  TechShop E-Commerce - Demarrage"
echo "========================================"

[ ! -d "venv" ] && python3 -m venv venv
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate

pip install -r requirements.txt --quiet

[ ! -f "instance/ecommerce.db" ] && python seed.py

echo ""
echo "  URL   : http://localhost:5000"
echo "  Admin : admin@shop.fr / Admin1234!"
echo ""
python run.py
