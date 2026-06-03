import cv2
import sys
from src.detector import SafetyDetector
from src.database import init_db, SessionLocal, SafetyViolationLog

def start_cctv_stream():
    print("[1/4] Initializing safety tracking database...")
    init_db()
    db_session = SessionLocal()

    print("[2/4] Initializing AI Safety Detector model...")
    sys.stdout.flush()
    detector = SafetyDetector()
        
    print("[3/4] Connecting to webcam source 0...")
    sys.stdout.flush()
    video_capture = cv2.VideoCapture(0)
    
    if not video_capture.isOpened():
        print("❌ Error: Could not open the webcam stream.")
        return

    print("[4/4] Camera connected! Launching live monitor window...")
    print("👉 Press 'q' inside the video window to stop.")
    sys.stdout.flush()

    alert_cooldown_counter = 0

    while True:
        ret, frame = video_capture.read()
        if not ret:
            break

        # 1. Get the bounding boxes and safety status from YOLO
        annotated_frame, violations = detector.process_frame(frame)

        # 2. Set default screen text (Green and Safe)
        alert_text = "STATUS: SAFE"
        text_color = (0, 255, 0) # Green (BGR format in OpenCV)

        # 3. If a violation is detected, change the text to Red and update the message
        if violations:
            missing_items = []
            for violation in violations:
                if violation["missing_helmet"]: missing_items.append("Helmet")
                if violation["missing_mask"]: missing_items.append("Mask")
            
            # Combine the missing items into a single string
            if missing_items:
                alert_text = f"ALERT: Missing {', '.join(missing_items)}!"
                text_color = (0, 0, 255) # Red 

            # Keep logging it to your local database silently in the background
            alert_cooldown_counter += 1
            if alert_cooldown_counter % 60 == 1:
                violation_summary = "No " + ", No ".join(missing_items)
                print(f"🚨 Logging to Database: {violation_summary}")
                new_log = SafetyViolationLog(
                    employee_name="Unknown Worker",
                    violation_type=violation_summary
                )
                db_session.add(new_log)
                db_session.commit()
        else:
            alert_cooldown_counter = 0

        # 4. Draw the text heavily onto the top-left corner of the video frame
        cv2.putText(
            img=annotated_frame,
            text=alert_text,
            org=(20, 50), # X, Y coordinates on the screen
            fontFace=cv2.FONT_HERSHEY_DUPLEX,
            fontScale=1.0,
            color=text_color,
            thickness=2,
            lineType=cv2.LINE_AA
        )

        # 5. Show the updated frame
        cv2.imshow("Industrial Safety Sentinel - CCTV Monitor", annotated_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    db_session.close()
    video_capture.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    start_cctv_stream()