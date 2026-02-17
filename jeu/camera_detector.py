import cv2
import numpy as np
from typing import List, Tuple, Optional

class CameraDetector:
    """
    Détecteur en temps réel pour Tic-Tac-Toe
    Utilise les points noirs comme référence et détecte les cubes colorés
    """

    def __init__(self):
        # Paramètres de détection des points noirs
        self.point_threshold = 80  # Seuil pour détecter les points noirs
        self.point_min_area = 50
        self.point_max_area = 800

        # Paramètres de détection des cubes (HSV)
        # Jaune (X - humain)
        self.yellow_lower = np.array([20, 100, 100])
        self.yellow_upper = np.array([30, 255, 255])

        # Rouge (O - Dobot) - Le rouge a 2 plages en HSV (0-10 et 170-180)
        self.red_lower1 = np.array([0, 100, 100])
        self.red_upper1 = np.array([10, 255, 255])
        self.red_lower2 = np.array([170, 100, 100])
        self.red_upper2 = np.array([180, 255, 255])

        # Positions des 9 points de référence
        self.reference_points = []

    def detect_reference_points(self, frame: np.ndarray) -> List[Tuple[int, int]]:
        """
        Détecte les 9 points noirs de référence

        Returns:
            Liste de 9 tuples (x, y) triés par position
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Seuillage pour isoler les points noirs
        _, thresh = cv2.threshold(blurred, self.point_threshold, 255, cv2.THRESH_BINARY_INV)

        # Trouver les contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        points = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if self.point_min_area < area < self.point_max_area:
                # Vérifier la circularité
                perimeter = cv2.arcLength(contour, True)
                if perimeter > 0:
                    circularity = 4 * np.pi * area / (perimeter ** 2)
                    if circularity > 0.4:  # Assez circulaire
                        M = cv2.moments(contour)
                        if M["m00"] != 0:
                            cx = int(M["m10"] / M["m00"])
                            cy = int(M["m01"] / M["m00"])
                            points.append((cx, cy))

        if len(points) < 9:
            return self.reference_points if len(self.reference_points) == 9 else []

        # Trier les points: par ligne (Y) puis par colonne (X)
        points.sort(key=lambda p: (p[1], p[0]))

        # Organiser en grille 3x3
        rows = []
        current_row = [points[0]]

        for point in points[1:]:
            if abs(point[1] - current_row[0][1]) < 50:
                current_row.append(point)
            else:
                current_row.sort(key=lambda p: p[0])
                rows.append(current_row)
                current_row = [point]

        current_row.sort(key=lambda p: p[0])
        rows.append(current_row)

        # Extraire les 9 premiers points
        grid_points = []
        for row in rows[:3]:
            grid_points.extend(row[:3])

        if len(grid_points) == 9:
            self.reference_points = grid_points

        return grid_points[:9] if len(grid_points) >= 9 else []

    def get_cell_roi(self, frame: np.ndarray, points: List[Tuple[int, int]], cell_index: int) -> Optional[np.ndarray]:
        """
        Extrait la région d'intérêt (ROI) pour une case donnée

        Args:
            frame: Image source
            points: Les 9 points de référence
            cell_index: Indice de la case (0-8)

        Returns:
            ROI de la case ou None
        """
        if len(points) < 9 or cell_index < 0 or cell_index > 8:
            return None

        px, py = points[cell_index]
        row = cell_index // 3
        col = cell_index % 3

        # Calculer la taille de la case
        if col < 2:
            cell_width = abs(points[cell_index + 1][0] - px)
        else:
            cell_width = abs(px - points[cell_index - 1][0])

        if row < 2:
            cell_height = abs(points[cell_index + 3][1] - py)
        else:
            cell_height = abs(py - points[cell_index - 3][1])

        # Définir la ROI autour du point
        margin_x = int(cell_width * 0.35)
        margin_y = int(cell_height * 0.35)

        h, w = frame.shape[:2]
        x1 = max(0, px - margin_x)
        x2 = min(w, px + margin_x)
        y1 = max(0, py - margin_y)
        y2 = min(h, py + margin_y)

        return frame[y1:y2, x1:x2]

    def detect_cube_in_roi(self, roi: np.ndarray) -> str:
        """
        Détecte la présence d'un cube dans une ROI

        Returns:
            '' = vide, 'X' = jaune, 'O' = rouge
        """
        if roi is None or roi.size == 0:
            return ''

        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

        # Masque jaune
        yellow_mask = cv2.inRange(hsv, self.yellow_lower, self.yellow_upper)

        # Masque rouge (2 plages car le rouge est à 0 et 180 en HSV)
        red_mask1 = cv2.inRange(hsv, self.red_lower1, self.red_upper1)
        red_mask2 = cv2.inRange(hsv, self.red_lower2, self.red_upper2)
        red_mask = cv2.bitwise_or(red_mask1, red_mask2)

        # Compter les pixels
        yellow_pixels = cv2.countNonZero(yellow_mask)
        red_pixels = cv2.countNonZero(red_mask)

        roi_area = roi.shape[0] * roi.shape[1]
        yellow_ratio = yellow_pixels / roi_area if roi_area > 0 else 0
        red_ratio = red_pixels / roi_area if roi_area > 0 else 0

        # Seuil de détection
        threshold = 0.08  # 8% de la ROI

        if yellow_ratio > threshold and yellow_ratio > red_ratio:
            return 'X'
        elif red_ratio > threshold:
            return 'O'
        else:
            return ''

    def detect_board_state(self, frame: np.ndarray) -> List[str]:
        """
        Détecte l'état complet du plateau

        Returns:
            Liste de 9 éléments: '', 'X', ou 'O'
        """
        points = self.detect_reference_points(frame)

        if len(points) < 9:
            return [''] * 9

        board_state = []
        for i in range(9):
            roi = self.get_cell_roi(frame, points, i)
            state = self.detect_cube_in_roi(roi)
            board_state.append(state)

        return board_state

    def draw_detection(self, frame: np.ndarray, board_state: List[str], points: List[Tuple[int, int]]) -> np.ndarray:
        """
        Dessine la détection sur l'image

        Returns:
            Image annotée
        """
        annotated = frame.copy()

        # Dessiner les points de référence
        if len(points) >= 9:
            for i, (px, py) in enumerate(points[:9]):
                # Point vert
                cv2.circle(annotated, (px, py), 5, (0, 255, 0), -1)
                # Numéro de case
                cv2.putText(annotated, str(i+1), (px+10, py-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Dessiner les cubes détectés
        for i, state in enumerate(board_state):
            if state != '' and len(points) >= 9:
                px, py = points[i]
                color = (0, 255, 255) if state == 'X' else (0, 0, 255)  # Jaune pour X, Rouge pour O
                cv2.putText(annotated, state, (px-20, py+30),
                           cv2.FONT_HERSHEY_SIMPLEX, 2, color, 4)

        return annotated

    def draw_board_overlay(self, frame: np.ndarray, board_state: List[str]) -> np.ndarray:
        """
        Dessine l'état du plateau en overlay

        Returns:
            Image avec overlay
        """
        h, w = frame.shape[:2]
        overlay = frame.copy()

        # Zone pour afficher le plateau
        box_h = 200
        box_w = 250
        box_x = w - box_w - 10
        box_y = 10

        # Fond semi-transparent
        cv2.rectangle(overlay, (box_x, box_y), (box_x + box_w, box_y + box_h),
                     (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, overlay)

        # Titre
        cv2.putText(overlay, "PLATEAU", (box_x + 60, box_y + 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        # Grille du plateau
        cell_size = 60
        start_x = box_x + 30
        start_y = box_y + 50

        for i in range(3):
            for j in range(3):
                idx = i * 3 + j
                x = start_x + j * cell_size
                y = start_y + i * cell_size

                # Case
                cv2.rectangle(overlay, (x, y), (x + cell_size, y + cell_size),
                             (100, 100, 100), 2)

                # Contenu
                state = board_state[idx]
                if state != '':
                    color = (0, 255, 255) if state == 'X' else (0, 0, 255)  # Jaune pour X, Rouge pour O
                    cv2.putText(overlay, state, (x + 15, y + 45),
                               cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)

        return overlay


def main():
    """Mode caméra en temps réel"""
    print("="*60)
    print("DETECTION TIC-TAC-TOE EN TEMPS REEL")
    print("="*60)
    print("\nControles:")
    print("  'q' - Quitter")
    print("  's' - Sauvegarder l'image actuelle")
    print("  'c' - Calibrer les couleurs (ajuster les seuils)")
    print("="*60)

    detector = CameraDetector()

    # Ouvrir la caméra (0 = caméra par défaut)
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("ERREUR: Impossible d'ouvrir la camera!")
        print("Verifiez que la camera est connectee.")
        return

    print("\nCamera ouverte avec succes!")
    print("Positionnez le plateau devant la camera...")

    while True:
        ret, frame = cap.read()

        if not ret:
            print("ERREUR: Impossible de lire l'image de la camera")
            break

        # Détecter l'état du plateau
        board_state = detector.detect_board_state(frame)

        # Annoter l'image
        points = detector.reference_points
        annotated = detector.draw_detection(frame, board_state, points)
        annotated = detector.draw_board_overlay(annotated, board_state)

        # Afficher le nombre de points détectés
        status = f"Points: {len(points)}/9"
        cv2.putText(annotated, status, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        # Afficher
        cv2.imshow('Tic-Tac-Toe Detection', annotated)

        # Gestion des touches
        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break
        elif key == ord('s'):
            # Sauvegarder l'image
            filename = f'capture_{len(board_state)}.jpg'
            cv2.imwrite(filename, frame)
            print(f"Image sauvegardee: {filename}")
        elif key == ord('c'):
            # Afficher les valeurs actuelles pour calibration
            print("\nValeurs actuelles:")
            print(f"  yellow_lower = {detector.yellow_lower}")
            print(f"  yellow_upper = {detector.yellow_upper}")
            print(f"  red_lower1 = {detector.red_lower1}")
            print(f"  red_upper1 = {detector.red_upper1}")
            print(f"  red_lower2 = {detector.red_lower2}")
            print(f"  red_upper2 = {detector.red_upper2}")

    cap.release()
    cv2.destroyAllWindows()
    print("\nCamera fermee.")


if __name__ == "__main__":
    main()
