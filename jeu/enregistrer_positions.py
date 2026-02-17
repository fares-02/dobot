from serial.tools import list_ports
import pydobot
import json
import os

# Fichier pour sauvegarder les positions
POSITIONS_FILE = "positions.json"

def connect_dobot():
    """Établit la connexion avec le Dobot"""
    print("Recherche des ports disponibles...")
    available_ports = list_ports.comports()
    print(f'Ports disponibles: {[x.device for x in available_ports]}')

    if not available_ports:
        print("ERREUR: Aucun port série trouvé. Vérifiez la connexion du Dobot.")
        return None

    port = available_ports[0].device
    print(f"Connexion au port: {port}")

    try:
        device = pydobot.Dobot(port=port, verbose=False)
        print("Connexion réussie!\n")
        return device
    except Exception as e:
        print(f"ERREUR lors de la connexion: {e}")
        return None

def load_positions():
    """Charge les positions depuis le fichier JSON"""
    if os.path.exists(POSITIONS_FILE):
        with open(POSITIONS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_positions(positions):
    """Sauvegarde les positions dans le fichier JSON"""
    with open(POSITIONS_FILE, 'w', encoding='utf-8') as f:
        json.dump(positions, f, indent=2, ensure_ascii=False)
    print(f"Positions sauvegardées dans {POSITIONS_FILE}")

def show_current_position(device):
    """Affiche la position actuelle du Dobot"""
    (x, y, z, r, j1, j2, j3, j4) = device.pose()
    print(f"\nPosition actuelle:")
    print(f"  Cartésien: x={x:.2f}, y={y:.2f}, z={z:.2f}, r={r:.2f}")
    print(f"  Joints: j1={j1:.2f}, j2={j2:.2f}, j3={j3:.2f}, j4={j4:.2f}")
    return (x, y, z, r)

def move_manually(device):
    """Mode de déplacement manuel pour positionner le Dobot"""
    print("\n" + "="*60)
    print("MODE DÉPLACEMENT MANUEL")
    print("="*60)
    print("Utilisez les commandes suivantes:")
    print("  x+/x-  : Déplacer en X (±10mm)")
    print("  y+/y-  : Déplacer en Y (±10mm)")
    print("  z+/z-  : Déplacer en Z (±10mm)")
    print("  x++/x--: Déplacer en X (±50mm)")
    print("  y++/y--: Déplacer en Y (±50mm)")
    print("  z++/z--: Déplacer en Z (±50mm)")
    print("  on     : Activer la pompe (sucker ON)")
    print("  off    : Désactiver la pompe (sucker OFF)")
    print("  pos    : Afficher la position actuelle")
    print("  ok     : Valider cette position")
    print("  quit   : Annuler et retourner au menu")
    print("="*60)

    while True:
        (x, y, z, r, _, _, _, _) = device.pose()

        cmd = input("\nCommande > ").strip().lower()

        if cmd == "quit":
            return None
        elif cmd == "ok":
            return (x, y, z, r)
        elif cmd == "pos":
            show_current_position(device)
        elif cmd == "x+":
            device.move_to(x + 10, y, z, r, wait=True)
            print(f"Déplacement: x={x+10:.2f}")
        elif cmd == "x-":
            device.move_to(x - 10, y, z, r, wait=True)
            print(f"Déplacement: x={x-10:.2f}")
        elif cmd == "y+":
            device.move_to(x, y + 10, z, r, wait=True)
            print(f"Déplacement: y={y+10:.2f}")
        elif cmd == "y-":
            device.move_to(x, y - 10, z, r, wait=True)
            print(f"Déplacement: y={y-10:.2f}")
        elif cmd == "z+":
            device.move_to(x, y, z + 10, r, wait=True)
            print(f"Déplacement: z={z+10:.2f}")
        elif cmd == "z-":
            device.move_to(x, y, z - 10, r, wait=True)
            print(f"Déplacement: z={z-10:.2f}")
        elif cmd == "x++":
            device.move_to(x + 50, y, z, r, wait=True)
            print(f"Déplacement: x={x+50:.2f}")
        elif cmd == "x--":
            device.move_to(x - 50, y, z, r, wait=True)
            print(f"Déplacement: x={x-50:.2f}")
        elif cmd == "y++":
            device.move_to(x, y + 50, z, r, wait=True)
            print(f"Déplacement: y={y+50:.2f}")
        elif cmd == "y--":
            device.move_to(x, y - 50, z, r, wait=True)
            print(f"Déplacement: y={y-50:.2f}")
        elif cmd == "z++":
            device.move_to(x, y, z + 50, r, wait=True)
            print(f"Déplacement: z={z+50:.2f}")
        elif cmd == "z--":
            device.move_to(x, y, z - 50, r, wait=True)
            print(f"Déplacement: z={z-50:.2f}")
        elif cmd == "on":
            device.suck(True)
            print("✓ Pompe ACTIVÉE (sucker ON)")
        elif cmd == "off":
            device.suck(False)
            print("✓ Pompe DÉSACTIVÉE (sucker OFF)")
        else:
            print("Commande inconnue!")

def record_position(device, positions):
    """Enregistre une nouvelle position"""
    print("\n" + "="*60)
    print("ENREGISTRER UNE NOUVELLE POSITION")
    print("="*60)

    name = input("Nom de la position (ex: case_1_1, cube_source_x): ").strip()

    if not name:
        print("Nom invalide!")
        return

    if name in positions:
        confirm = input(f"La position '{name}' existe déjà. Écraser? (o/n): ").strip().lower()
        if confirm != 'o':
            print("Annulé.")
            return

    print("\nDéplacez le Dobot à la position souhaitée.")
    position = move_manually(device)

    if position is None:
        print("Enregistrement annulé.")
        return

    positions[name] = {
        "x": round(position[0], 2),
        "y": round(position[1], 2),
        "z": round(position[2], 2),
        "r": round(position[3], 2)
    }

    print(f"\n✓ Position '{name}' enregistrée:")
    print(f"  x={position[0]:.2f}, y={position[1]:.2f}, z={position[2]:.2f}, r={position[3]:.2f}")

def list_positions(positions):
    """Affiche toutes les positions enregistrées"""
    print("\n" + "="*60)
    print("POSITIONS ENREGISTRÉES")
    print("="*60)

    if not positions:
        print("Aucune position enregistrée.")
        return

    for name, pos in positions.items():
        print(f"\n{name}:")
        print(f"  x={pos['x']:.2f}, y={pos['y']:.2f}, z={pos['z']:.2f}, r={pos['r']:.2f}")

def go_to_position(device, positions):
    """Se déplace vers une position enregistrée"""
    print("\n" + "="*60)
    print("ALLER À UNE POSITION")
    print("="*60)

    if not positions:
        print("Aucune position enregistrée.")
        return

    print("\nPositions disponibles:")
    for i, name in enumerate(positions.keys(), 1):
        print(f"  {i}. {name}")

    choice = input("\nChoisissez une position (nom ou numéro): ").strip()

    # Chercher par numéro ou par nom
    if choice.isdigit():
        idx = int(choice) - 1
        names = list(positions.keys())
        if 0 <= idx < len(names):
            name = names[idx]
        else:
            print("Numéro invalide!")
            return
    else:
        name = choice

    if name not in positions:
        print(f"Position '{name}' introuvable!")
        return

    pos = positions[name]
    print(f"\nDéplacement vers '{name}'...")
    device.move_to(pos['x'], pos['y'], pos['z'], pos['r'], wait=True)
    print(f"✓ Position atteinte: x={pos['x']:.2f}, y={pos['y']:.2f}, z={pos['z']:.2f}")

def delete_position(positions):
    """Supprime une position enregistrée"""
    print("\n" + "="*60)
    print("SUPPRIMER UNE POSITION")
    print("="*60)

    if not positions:
        print("Aucune position enregistrée.")
        return

    print("\nPositions disponibles:")
    for i, name in enumerate(positions.keys(), 1):
        print(f"  {i}. {name}")

    choice = input("\nQuelle position supprimer? (nom ou numéro): ").strip()

    # Chercher par numéro ou par nom
    if choice.isdigit():
        idx = int(choice) - 1
        names = list(positions.keys())
        if 0 <= idx < len(names):
            name = names[idx]
        else:
            print("Numéro invalide!")
            return
    else:
        name = choice

    if name not in positions:
        print(f"Position '{name}' introuvable!")
        return

    confirm = input(f"Supprimer '{name}'? (o/n): ").strip().lower()
    if confirm == 'o':
        del positions[name]
        print(f"✓ Position '{name}' supprimée.")

def test_sucker(device):
    """Test de la pompe (sucker)"""
    print("\n" + "="*60)
    print("TEST DE LA POMPE")
    print("="*60)
    print("1. Activer la pompe (ON)")
    print("2. Désactiver la pompe (OFF)")
    print("3. Test cycle (ON → attendre 2s → OFF)")
    print("0. Retour au menu")
    print("="*60)

    choice = input("\nChoix > ").strip()

    if choice == "1":
        device.suck(True)
        print("✓ Pompe ACTIVÉE")
    elif choice == "2":
        device.suck(False)
        print("✓ Pompe DÉSACTIVÉE")
    elif choice == "3":
        print("Test en cours...")
        device.suck(True)
        print("  → Pompe ACTIVÉE")
        device.wait(2000)
        print("  → Attente 2 secondes...")
        device.suck(False)
        print("  → Pompe DÉSACTIVÉE")
        print("✓ Test terminé")

def main_menu():
    """Menu principal"""
    print("\n" + "="*60)
    print("GESTIONNAIRE DE POSITIONS DOBOT")
    print("="*60)
    print("1. Enregistrer une nouvelle position")
    print("2. Lister toutes les positions")
    print("3. Aller à une position")
    print("4. Supprimer une position")
    print("5. Afficher la position actuelle")
    print("6. Mode déplacement manuel")
    print("7. Test de la pompe (sucker)")
    print("0. Quitter")
    print("="*60)

def main():
    # Connexion au Dobot
    device = connect_dobot()
    if device is None:
        return

    # Charger les positions existantes
    positions = load_positions()
    print(f"{len(positions)} position(s) chargée(s) depuis {POSITIONS_FILE}")

    try:
        while True:
            main_menu()
            choice = input("\nChoix > ").strip()

            if choice == "0":
                # Sauvegarder avant de quitter
                save_positions(positions)
                break
            elif choice == "1":
                record_position(device, positions)
                save_positions(positions)
            elif choice == "2":
                list_positions(positions)
            elif choice == "3":
                go_to_position(device, positions)
            elif choice == "4":
                delete_position(positions)
                save_positions(positions)
            elif choice == "5":
                show_current_position(device)
            elif choice == "6":
                print("\nMode déplacement manuel...")
                move_manually(device)
            elif choice == "7":
                test_sucker(device)
            else:
                print("Choix invalide!")

    except KeyboardInterrupt:
        print("\n\nInterrompu par l'utilisateur")
        save_positions(positions)
    except Exception as e:
        print(f"\n\nERREUR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\nFermeture de la connexion...")
        device.close()
        print("Connexion fermée.")

if __name__ == "__main__":
    main()
