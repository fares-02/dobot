from typing import List, Optional, Tuple
import random

class TicTacToeGame:
    """Logique du jeu Tic-Tac-Toe avec IA"""

    def __init__(self):
        # État du plateau: '' = vide, 'X' = humain (jaune), 'O' = Dobot (bleu)
        self.board = [''] * 9
        self.current_player = 'X'  # L'humain commence
        self.winner = None
        self.game_over = False

        # Lignes gagnantes (indices)
        self.winning_lines = [
            [0, 1, 2],  # Ligne 1
            [3, 4, 5],  # Ligne 2
            [6, 7, 8],  # Ligne 3
            [0, 3, 6],  # Colonne 1
            [1, 4, 7],  # Colonne 2
            [2, 5, 8],  # Colonne 3
            [0, 4, 8],  # Diagonale \
            [2, 4, 6],  # Diagonale /
        ]

    def update_board(self, board_state: List[str]):
        """Met à jour l'état du plateau depuis la détection caméra"""
        self.board = board_state.copy()

    def get_empty_cells(self) -> List[int]:
        """Retourne les indices des cases vides"""
        return [i for i, cell in enumerate(self.board) if cell == '']

    def check_winner(self) -> Optional[str]:
        """Vérifie s'il y a un gagnant"""
        for line in self.winning_lines:
            if (self.board[line[0]] == self.board[line[1]] == self.board[line[2]]
                    and self.board[line[0]] != ''):
                return self.board[line[0]]
        return None

    def is_board_full(self) -> bool:
        """Vérifie si le plateau est plein"""
        return '' not in self.board

    def check_game_over(self) -> Tuple[bool, Optional[str]]:
        """
        Vérifie si le jeu est terminé

        Returns:
            (game_over, winner) où winner peut être 'X', 'O', 'draw', ou None
        """
        winner = self.check_winner()
        if winner:
            self.game_over = True
            self.winner = winner
            return True, winner

        if self.is_board_full():
            self.game_over = True
            self.winner = 'draw'
            return True, 'draw'

        return False, None

    def get_ai_move(self, difficulty: str = 'hard') -> Optional[int]:
        """
        Détermine le meilleur coup pour le Dobot (IA)

        Args:
            difficulty: 'easy', 'medium', 'hard'

        Returns:
            Indice de la case où jouer (0-8), ou None si aucun coup possible
        """
        empty_cells = self.get_empty_cells()

        if not empty_cells:
            return None

        if difficulty == 'easy':
            return random.choice(empty_cells)
        elif difficulty == 'medium':
            # 50% stratégique, 50% aléatoire
            if random.random() < 0.5:
                return self._minimax_move()
            else:
                return random.choice(empty_cells)
        else:  # hard
            return self._minimax_move()

    def _minimax_move(self) -> Optional[int]:
        """Utilise l'algorithme Minimax pour trouver le meilleur coup"""
        empty_cells = self.get_empty_cells()

        if not empty_cells:
            return None

        # Priorité 1: Gagner si possible
        for cell in empty_cells:
            self.board[cell] = 'O'
            if self.check_winner() == 'O':
                self.board[cell] = ''
                return cell
            self.board[cell] = ''

        # Priorité 2: Bloquer l'adversaire s'il peut gagner
        for cell in empty_cells:
            self.board[cell] = 'X'
            if self.check_winner() == 'X':
                self.board[cell] = ''
                return cell
            self.board[cell] = ''

        # Priorité 3: Prendre le centre si disponible
        if 4 in empty_cells:
            return 4

        # Priorité 4: Prendre un coin
        corners = [0, 2, 6, 8]
        available_corners = [c for c in corners if c in empty_cells]
        if available_corners:
            return random.choice(available_corners)

        # Priorité 5: Prendre un bord
        return random.choice(empty_cells)

    def make_move(self, position: int, player: str) -> bool:
        """
        Effectue un coup sur le plateau

        Args:
            position: Indice de la case (0-8)
            player: 'X' ou 'O'

        Returns:
            True si le coup est valide, False sinon
        """
        if position < 0 or position > 8:
            return False

        if self.board[position] != '':
            return False

        self.board[position] = player
        return True

    def display_board(self):
        """Affiche le plateau dans la console"""
        print("\nPlateau actuel:")
        print("-------------")
        for i in range(3):
            row = self.board[i*3:(i+1)*3]
            display_row = [cell if cell else str(i*3 + j + 1) for j, cell in enumerate(row)]
            print(f" {display_row[0]} | {display_row[1]} | {display_row[2]} ")
            if i < 2:
                print("-----------")
        print("-------------\n")

    def get_board_changes(self, old_board: List[str]) -> List[int]:
        """
        Compare l'ancien plateau avec l'actuel et retourne les cases modifiées

        Args:
            old_board: Ancien état du plateau

        Returns:
            Liste des indices des cases qui ont changé
        """
        changes = []
        for i in range(9):
            if old_board[i] != self.board[i]:
                changes.append(i)
        return changes

    def reset(self):
        """Réinitialise le jeu"""
        self.board = [''] * 9
        self.current_player = 'X'
        self.winner = None
        self.game_over = False


def test_game_logic():
    """Fonction de test pour la logique du jeu"""
    print("=== TEST DE LA LOGIQUE DU JEU ===\n")

    game = TicTacToeGame()

    # Simuler une partie
    print("Partie de test:")
    game.display_board()

    # Humain joue case 5 (centre)
    print("Humain (X) joue case 5")
    game.make_move(4, 'X')
    game.display_board()

    # Dobot réagit
    print("Dobot (O) joue...")
    ai_move = game.get_ai_move('hard')
    print(f"Dobot choisit la case {ai_move + 1}")
    game.make_move(ai_move, 'O')
    game.display_board()

    # Vérifier l'état du jeu
    game_over, winner = game.check_game_over()
    if game_over:
        if winner == 'draw':
            print("Match nul!")
        else:
            print(f"Le gagnant est: {winner}")
    else:
        print("Le jeu continue...")

    print("\n=== TEST DE DÉTECTION DE VICTOIRE ===\n")

    # Test: ligne horizontale
    game2 = TicTacToeGame()
    game2.board = ['X', 'X', 'X', '', 'O', '', '', 'O', '']
    game2.display_board()
    game_over, winner = game2.check_game_over()
    print(f"Jeu terminé: {game_over}, Gagnant: {winner}")

    # Test: diagonale
    game3 = TicTacToeGame()
    game3.board = ['O', 'X', '', 'X', 'O', '', '', '', 'O']
    game3.display_board()
    game_over, winner = game3.check_game_over()
    print(f"Jeu terminé: {game_over}, Gagnant: {winner}")


if __name__ == "__main__":
    test_game_logic()
