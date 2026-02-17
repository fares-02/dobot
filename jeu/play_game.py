from serial.tools import list_ports
import pydobot
import json
import time
import cv2
from camera_detector import CameraDetector
from game_logic import TicTacToeGame

class TicTacToeController:
    """Contrôleur principal du jeu Tic-Tac-Toe avec Dobot et caméra"""

    def __init__(self):
        self.detector = CameraDetector()
        self.game = TicTacToeGame()
        self.dobot = None
        self.camera = None
        self.config = self.load_config()

    def load_config(self) -> dict:
        """Charge la configuration"""
        try:
            with open("positions.json", 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("WARN: positions.json non trouve. Utilisez enregistrer_positions.py")
            return {}

    def connect_dobot(self) -> bool:
        """Connecte le Dobot"""
        print("\n[1] Connexion au Dobot...")
        ports = list_ports.comports()

        if not ports:
            print("  ERREUR: Aucun port serie trouve")
            return False

        port = ports[0].device
        try:
            self.dobot = pydobot.Dobot(port=port, verbose=False)
            print(f"  OK: Connecte sur {port}")
            return True
        except Exception as e:
            print(f"  ERREUR: {e}")
            return False

    def connect_camera(self, camera_index: int = 0) -> bool:
        """Connecte la caméra"""
        print(f"\n[2] Connexion a la camera {camera_index}...")
        self.camera = cv2.VideoCapture(camera_index)

        if not self.camera.isOpened():
            print("  ERREUR: Impossible d'ouvrir la camera")
            return False

        print("  OK: Camera ouverte")
        return True

    def capture_board_state(self) -> list:
        """Capture l'état actuel du plateau via la caméra"""
        if not self.camera:
            return [''] * 9

        ret, frame = self.camera.read()
        if not ret:
            print("  ERREUR: Impossible de lire la camera")
            return [''] * 9

        return self.detector.detect_board_state(frame)

    def show_camera_view(self, board_state: list):
        """Affiche la vue de la caméra avec détection"""
        if not self.camera:
            return

        ret, frame = self.camera.read()
        if ret:
            points = self.detector.reference_points
            annotated = self.detector.draw_detection(frame, board_state, points)
            annotated = self.detector.draw_board_overlay(annotated, board_state)

            cv2.imshow('Jeu Tic-Tac-Toe', annotated)
            cv2.waitKey(1)

    def move_cube(self, cube_index: int, cell_number: int):
        """
        Déplace un cube vers une case en passant par les positions de sécurité

        Trajet:
        1. init (position de sécurité initiale)
        2. avant_src (position d'approche avant src)
        3. src (au-dessus du cube rouge)
        4. Activer la pompe
        5. avant_src (remonter avec le cube)
        6. init (retour sécurité avec cube)
        7. case_X (position cible sur le plateau)
        8. Déposer le cube
        9. init (retour final)

        Note: Le cube rouge est toujours à la position 'src',
        vous devez placer manuellement un nouveau cube à cet endroit à chaque tour.
        """
        if not self.dobot:
            print("  ERREUR: Dobot non connecte")
            return

        # Vérifier les positions nécessaires
        required_positions = ['init', 'avant_src', 'src', f'case{cell_number}']
        for pos in required_positions:
            if pos not in self.config:
                print(f"  ERREUR: Position '{pos}' manquante dans positions.json")
                return

        init_pos = self.config['init']
        avant_src_pos = self.config['avant_src']
        src_pos = self.config['src']
        target_pos = self.config[f'case{cell_number}']

        print(f"  Deplacement du cube rouge vers case {cell_number}...")

        try:
            # Étape 1: Départ depuis init
            print("    [1/9] Position init (depart)...")
            self.dobot.move_to(init_pos['x'], init_pos['y'], init_pos['z'], init_pos['r'], wait=True)

            # Étape 2: Aller à avant_src (approche)
            print("    [2/9] Approche avant_src...")
            self.dobot.move_to(avant_src_pos['x'], avant_src_pos['y'], avant_src_pos['z'], avant_src_pos['r'], wait=True)

            # Étape 3: Descendre vers src (position du cube)
            print("    [3/9] Descente vers src (cube)...")
            self.dobot.move_to(src_pos['x'], src_pos['y'], src_pos['z'], src_pos['r'], wait=True)

            # Étape 4: Activer le sucker
            print("    [4/9] Activation pompe...")
            self.dobot.suck(True)
            self.dobot.wait(1500)  # Attendre que le vide se forme

            # Étape 5: Remonter à avant_src avec le cube
            print("    [5/9] Remontee avant_src avec cube...")
            self.dobot.move_to(avant_src_pos['x'], avant_src_pos['y'], avant_src_pos['z'], avant_src_pos['r'], wait=True)

            # Étape 6: Retour à init avec le cube
            print("    [6/9] Retour init avec cube...")
            self.dobot.move_to(init_pos['x'], init_pos['y'], init_pos['z'], init_pos['r'], wait=True)

            # Étape 7: Aller à la case cible
            print(f"    [7/9] Vers case {cell_number}...")
            self.dobot.move_to(target_pos['x'], target_pos['y'], target_pos['z'], target_pos['r'], wait=True)

            # Étape 8: Déposer le cube
            print("    [8/9] Depot du cube...")
            self.dobot.suck(False)
            self.dobot.wait(1000)

            # Étape 9: Retour à init
            print("    [9/9] Retour position securite...")
            self.dobot.move_to(init_pos['x'], init_pos['y'], init_pos['z'], init_pos['r'], wait=True)

            print("  OK: Cube deplace avec succes!")

        except Exception as e:
            print(f"  ERREUR: {e}")
            self.dobot.suck(False)  # Désactiver le sucker en cas d'erreur
            # Tenter de retourner à init
            try:
                self.dobot.move_to(init_pos['x'], init_pos['y'], init_pos['z'], init_pos['r'], wait=True)
            except:
                pass

    def play(self):
        """Boucle principale du jeu"""
        print("\n" + "="*60)
        print("JEU TIC-TAC-TOE: HUMAIN vs DOBOT")
        print("="*60)
        print("Humain (X) = Cubes jaunes")
        print("Dobot (O) = Cubes rouges")
        print("="*60)

        # Connexions
        if not self.connect_dobot():
            return

        if not self.connect_camera():
            return

        # État initial
        print("\n[3] Detection de l'etat initial...")
        time.sleep(1)
        board_state = self.capture_board_state()
        self.game.update_board(board_state)
        self.game.display_board()
        self.show_camera_view(board_state)

        # Boucle de jeu
        while not self.game.game_over:
            print("\n" + "="*60)
            print("TOUR DE L'HUMAIN (X)")
            print("="*60)
            print("Placez un cube jaune sur le plateau...")

            input("Appuyez sur ENTREE quand c'est fait...")

            # Détecter le coup
            print("Detection du coup...")
            new_state = self.capture_board_state()

            # Mettre à jour l'état
            self.game.update_board(new_state)
            self.game.display_board()
            self.show_camera_view(new_state)

            # Vérifier fin de jeu
            game_over, winner = self.game.check_game_over()
            if game_over:
                self.announce_result(winner)
                break

            # Tour du Dobot
            print("\n" + "="*60)
            print("TOUR DU DOBOT (O)")
            print("="*60)

            ai_move = self.game.get_ai_move('hard')
            if ai_move is not None:
                print(f"Le Dobot choisit la case {ai_move + 1}")

                # Demander à l'utilisateur de placer un cube rouge à src
                print("\nPlacez un cube ROUGE a la position 'src'")
                input("Appuyez sur ENTREE quand c'est fait...")

                # Déplacer le cube
                cube_index = self.game.board.count('O')
                self.move_cube(cube_index, ai_move + 1)

                # Mettre à jour
                self.game.make_move(ai_move, 'O')

                # Attendre stabilisation
                time.sleep(2)

                # Re-détecter
                new_state = self.capture_board_state()
                self.game.update_board(new_state)
                self.game.display_board()
                self.show_camera_view(new_state)

                # Vérifier fin de jeu
                game_over, winner = self.game.check_game_over()
                if game_over:
                    self.announce_result(winner)
                    break

        # Fermeture
        if self.camera:
            self.camera.release()
            cv2.destroyAllWindows()

        if self.dobot:
            self.dobot.close()

        print("\nMerci d'avoir joue!")

    def announce_result(self, winner: str):
        """Annonce le résultat du jeu"""
        print("\n" + "="*60)
        print("FIN DU JEU!")
        print("="*60)

        if winner == 'draw':
            print("MATCH NUL!")
        elif winner == 'X':
            print("L'HUMAIN A GAGNE!")
        else:
            print("LE DOBOT A GAGNE!")

        print("="*60)


def main():
    controller = TicTacToeController()
    controller.play()


if __name__ == "__main__":
    main()
