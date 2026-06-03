import cv2
from ultralytics import YOLO

class SafetyDetector:
    def __init__(self, model_path="yolov8n.pt"):
        # This downloads the base YOLO model automatically the first time you run it.
        # Later, we will replace this with a model trained specifically on hardhats/masks.
        self.model = YOLO(model_path)
        
        # Define the class IDs based on your trained model.
        # In a custom PPE model, these IDs will map to your specific training classes.
        self.PERSON_CLASS = 0
        self.HELMET_CLASS = 1 
        self.MASK_CLASS = 2

    def check_overlap(self, box1, box2):
        """
        Calculates if two bounding boxes overlap (Intersection over Union).
        We use this to check if a helmet is actually ON a person's head, 
        not just sitting on a table in the background.
        """
        x1, y1, w1, h1 = box1
        x2, y2, w2, h2 = box2
        
        # Check if the boxes intersect
        if x1 < x2 + w2 and x1 + w1 > x2 and y1 < y2 + h2 and y1 + h1 > y2:
            return True
        return False

    def process_frame(self, frame):
        """
        Runs YOLO inference on a single frame and flags safety violations.
        """
        # Run the AI model on the image
        results = self.model(frame, verbose=False)[0]
        
        persons = []
        helmets = []
        masks = []

        # Loop through all detected objects
        for box in results.boxes:
            class_id = int(box.cls[0].item())
            confidence = box.conf[0].item()
            
            # Get bounding box coordinates [x, y, width, height]
            x, y, w, h = box.xywh[0].tolist()
            bbox = (x, y, w, h)

            if class_id == self.PERSON_CLASS and confidence > 0.5:
                persons.append(bbox)
            elif class_id == self.HELMET_CLASS and confidence > 0.5:
                helmets.append(bbox)
            elif class_id == self.MASK_CLASS and confidence > 0.5:
                masks.append(bbox)

        violations = []

        # Logic: Check every person to see if they have overlapping safety gear
        for person_box in persons:
            has_helmet = any(self.check_overlap(person_box, h_box) for h_box in helmets)
            has_mask = any(self.check_overlap(person_box, m_box) for m_box in masks)

            if not has_helmet or not has_mask:
                # We found a violation! Capture the coordinates.
                violations.append({
                    "person_box": person_box,
                    "missing_helmet": not has_helmet,
                    "missing_mask": not has_mask
                })

        return results.plot(), violations # Returns the drawn image and list of violations