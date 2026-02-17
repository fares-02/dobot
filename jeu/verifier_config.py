import json
import os
from serial.tools import list_ports
import cv2

print("="*60)
print("VERIFICATION DE LA CONFIGURATION")
print("="*60)

# 1. Vérifier positions.json
print("\n[1] Verification de positions.json...")
if os.path.exists("positions.json"):
    with open("positions.json", 'r') as f:
        positions = json.load(f)

    # Cases
    cases_ok = all(f"case{i}" in positions for i in range(1, 10))
    cases_count = sum(1 for k in positions.keys() if k.startswith("case"))

    # Positions essentielles
    essential = ['init', 'avant_src', 'src']
    essential_ok = all(pos in positions for pos in essential)

    print(f"  Fichier trouve: OUI")
    print(f"  Cases du plateau: {cases_count}/9 {'OK' if cases_ok else 'MANQUANT'}")
    print(f"  Positions essentielles (init, avant_src, src): {'OK' if essential_ok else 'MANQUANT'}")

    if not cases_ok:
        missing = [f"case{i}" for i in range(1, 10) if f"case{i}" not in positions]
        print(f"    Positions manquantes: {', '.join(missing)}")

    if not essential_ok:
        missing = [pos for pos in essential if pos not in positions]
        print(f"    Positions manquantes: {', '.join(missing)}")
else:
    print("  Fichier trouve: NON")
    print("  Lancez: python enregistrer_positions.py")

# 2. Vérifier le Dobot
print("\n[2] Verification du Dobot...")
ports = list_ports.comports()
if ports:
    print(f"  Ports series detectes: {len(ports)}")
    for port in ports:
        print(f"    - {port.device}")
    print("  Dobot: PROBABLEMENT OK")
else:
    print("  Aucun port serie trouve")
    print("  Verifiez que le Dobot est branche")

# 3. Vérifier la caméra
print("\n[3] Verification de la camera...")
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print("  Camera 0: OK")
    cap.release()
else:
    print("  Camera 0: NON DISPONIBLE")
    print("  Essayez un autre index ou verifiez la connexion")

# 4. Vérifier les fichiers Python
print("\n[4] Verification des fichiers necessaires...")
required_files = [
    "camera_detector.py",
    "play_game.py",
    "game_logic.py",
    "enregistrer_positions.py"
]

all_present = True
for file in required_files:
    exists = os.path.exists(file)
    print(f"  {file}: {'OK' if exists else 'MANQUANT'}")
    if not exists:
        all_present = False

# Résumé
print("\n" + "="*60)
print("RESUME")
print("="*60)

ready = True

if not os.path.exists("positions.json"):
    print("[X] positions.json manquant")
    ready = False
elif not (cases_ok and essential_ok):
    print("[X] Positions incompletes dans positions.json")
    ready = False
else:
    print("[OK] Positions enregistrees")

if not ports:
    print("[X] Dobot non detecte")
    ready = False
else:
    print("[OK] Dobot detecte")

if not cap.isOpened():
    print("[X] Camera non disponible")
    ready = False
else:
    print("[OK] Camera disponible")

if not all_present:
    print("[X] Fichiers manquants")
    ready = False
else:
    print("[OK] Tous les fichiers presents")

print("="*60)

if ready:
    print("\n🎉 TOUT EST PRET POUR LE TEST !")
    print("\nProchainesetapes:")
    print("1. python camera_detector.py  → Tester detection")
    print("2. python test.py             → Tester Dobot")
    print("3. python play_game.py        → JOUER !")
else:
    print("\n! CONFIGURATION INCOMPLETE")
    print("\nActions necessaires:")
    if not os.path.exists("positions.json") or not (cases_ok and essential_ok):
        print("  - Lancez: python enregistrer_positions.py")
    if not ports:
        print("  - Branchez le Dobot via USB")
    if not cap.isOpened():
        print("  - Verifiez la connexion de la camera")

print()
