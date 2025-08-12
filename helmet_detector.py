import cv2
from ultralytics import YOLO
from geopy.distance import geodesic
import gpsd

# Load the trained YOLO model
model = YOLO("runs/detect/train2/weights/best.pt")  # Update path if needed

# List of restricted locations (latitude, longitude)
restricted_areas = [
    (10.938238, 76.958025)
        # Example: Update with real locations
]

# Speed limits
DEFAULT_SPEED = 60
LIMITED_SPEED = 40
NO_HELMET_SPEED = 10
def is_near_restricted_area(current_location, radius=0.5):
    """Check if the current location is near a restricted area within a given radius (km)."""
    for area in restricted_areas:
        if geodesic(current_location, area).km <= radius:
            return True
    return False


def helmet_detection(shared_data):
    """Perform helmet detection and speed limitation based on GPS location."""
    cap = cv2.VideoCapture(0)  # Open laptop camera
    if not cap.isOpened():
        print("Error: Unable to access the camera.")
        return

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        # Run YOLO model on the frame
        results = model(frame)
        best_detection = None  # Store the most confident detection
        helmet_detected = False  # Default to no helmet

        frame_height, frame_width, _ = frame.shape  # Get frame size

        for result in results:
            for box in result.boxes:
                confidence = box.conf[0].item()  # Convert confidence to float
                if confidence < 0.6:  # Ignore low-confidence detections
                    continue

                x1, y1, x2, y2 = map(int, box.xyxy[0])
                label_id = int(box.cls[0].item())  # Get class ID
                label = "Helmet" if label_id == 1 else "No Helmet"
                box_width = x2 - x1
                box_height = y2 - y1

                # Ignore detections that are too large or too small (distance handling)
                if box_width > frame_width * 0.8 or box_height > frame_height * 0.8:
                    continue  # Ignore extreme close-ups
                if box_width < frame_width * 0.1 or box_height < frame_height * 0.1:
                    continue  # Ignore tiny detections (false positives)

                # Update best detection if it has a higher confidence
                if best_detection is None or confidence > best_detection["conf"]:
                    best_detection = {"x1": x1, "y1": y1, "x2": x2, "y2": y2,
                                      "conf": confidence, "label": label, "class_id": label_id}

        # If a valid detection exists, update display
        if best_detection:
            color = (0, 255, 0) if best_detection["label"] == "Helmet" else (0, 0, 255)
            cv2.rectangle(frame, (best_detection["x1"], best_detection["y1"]),
                          (best_detection["x2"], best_detection["y2"]), color, 3)
            cv2.putText(frame, f"{best_detection['label']} ({best_detection['conf']:.2f})",
                        (best_detection["x1"], best_detection["y1"] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            # Determine speed based on detection
            helmet_detected = best_detection["class_id"] == 1  # Class 1 is Helmet

        # Get current location
        current_location = (10.938238, 76.958025)
        #current_location = (11.036220,76.866214)
        if current_location:
            if is_near_restricted_area(current_location):
                speed = LIMITED_SPEED if helmet_detected else NO_HELMET_SPEED # Limit to 40 km/h near schools/hospitals
            else:
                speed = DEFAULT_SPEED if helmet_detected else NO_HELMET_SPEED
        else:
            speed = DEFAULT_SPEED if helmet_detected else NO_HELMET_SPEED  # Default if no GPS

        # Store in shared data
        shared_data["helmet"] = helmet_detected
        shared_data["speed"] = speed

        # Display speed on screen
        cv2.putText(frame, f"Speed: {speed} km/h", (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Show the frame (camera display)
        cv2.imshow("Helmet Detection", frame)


        # Press 'q' to exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
