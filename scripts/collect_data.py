
import cv2
import os

def collect_face_data():
   
    name = input("Enter person's name (no spaces, e.g. Sreeharsha): ").strip()

    if not name:
        print("Name cannot be empty.")
        return

    
    save_path = os.path.join("data", name)
    os.makedirs(save_path, exist_ok=True)

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    count = 0          
    total_needed = 30  

    print(f"\nCollecting {total_needed} photos for '{name}'")
    print("Look at the camera. Turn slightly left and right for variety.")
    print("Press Q to quit early.\n")

    while count < total_needed:
        ret, frame = cap.read()

        if not ret:
            print("Failed to read frame.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

        if len(faces) == 1:
            count += 1
            filename = os.path.join(save_path, f"{count:03d}.jpg")
            cv2.imwrite(filename, frame)

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            print(f"Saved photo {count}/{total_needed}")

        cv2.putText(frame, f"{name}: {count}/{total_needed}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Collecting Face Data - Press Q to quit", frame)

        cv2.waitKey(200)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    print(f"\nDone! Saved {count} photos to {save_path}/")
    print("Run this script again for the next person.")

if __name__ == "__main__":
    collect_face_data()