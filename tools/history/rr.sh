set -e
python tweak.py
g++ -O3 route.cpp -o route
./route <pads >routes 2>fails
head -16 fails
bash p.sh route
