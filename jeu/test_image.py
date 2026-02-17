import cv2
import sys
from camera_detector import CameraDetector

def test_image(image_path: str):
    """Teste la détection sur une image statique"""
    print("="*60)
    print(f"TEST SUR IMAGE: {image_path}")
    print("="*60)

    # Charger l'image
    frame = cv2.imread(image_path)
    if frame is None:
        print(f"ERREUR: Impossible de charger {image_path}")
        return

    detector = CameraDetector()

    # Détecter
    print("\nDetection en cours...")
    board_state = detector.detect_board_state(frame)

    # Afficher les résultats
    print("\n" + "="*60)
    print("ETAT DU PLATEAU")
    print("="*60)

    for i in range(3):
        row = board_state[i*3:(i+1)*3]
        nums = [str(i*3+j+1) for j in range(3)]
        display = [cell if cell else '.' for cell in row]
        print(f"  {nums[0]}:[{display[0]}]  {nums[1]}:[{display[1]}]  {nums[2]}:[{display[2]}]")
        if i < 2:
            print("  -------------------------")

    # Statistiques
    x_count = board_state.count('X')
    o_count = board_state.count('O')
    empty_count = board_state.count('')

    print(f"\nStatistiques:")
    print(f"  X (Jaune/Humain): {x_count}")
    print(f"  O (Bleu/Dobot):   {o_count}")
    print(f"  Cases vides:      {empty_count}")
    print("="*60)

    # Créer la visualisation
    points = detector.reference_points
    annotated = detector.draw_detection(frame, board_state, points)
    annotated = detector.draw_board_overlay(annotated, board_state)

    # Afficher
    cv2.imshow('Detection', annotated)
    print("\nAppuyez sur une touche pour fermer...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    # Sauvegarder
    output_path = 'detection_result.jpg'
    cv2.imwrite(output_path, annotated)
    print(f"Resultat sauvegarde: {output_path}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_image(sys.argv[1])
    else:
        test_image("default.jpg")
