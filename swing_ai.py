import cv2
import os
import urllib.request
import math
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# 1. AI-Modell inställningar
model_url = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task"
if not os.path.exists("pose_landmarker.task"):
    print("Laddar ner AI-modellen...")
    urllib.request.urlretrieve(model_url, "pose_landmarker.task")

base_options = python.BaseOptions(model_asset_path='pose_landmarker.task')
options = vision.PoseLandmarkerOptions(base_options=base_options, output_segmentation_masks=False)
detector = vision.PoseLandmarker.create_from_options(options)

# 2. Välj vilken video du vill testa (swing1.mp4 eller swing2.mp4)
video_path = "videos/golfswing1.mp4" 

cap = cv2.VideoCapture(video_path)

# Funktion för att räkna ut vinkeln på ryggraden mot en vertikal linje
def calculate_spine_angle(shoulder_mid, hip_mid):
    # Räkna ut skillnaden i x- och y-led
    dx = shoulder_mid[0] - hip_mid[0]
    dy = shoulder_mid[1] - hip_mid[1]
    
    # Räkna ut vinkeln i radianer och gör om till grader
    angle_radians = math.atan2(dx, dy)
    angle_degrees = abs(math.degrees(angle_radians))
    
    # Justera så att 0 grader är spikrak upprätt rygg
    return round(180 - angle_degrees)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    skala = 0.5 
    bredd = int(frame.shape[1] * skala)
    höjd = int(frame.shape[0] * skala)
    frame = cv2.resize(frame, (bredd, höjd))
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
    detection_result = detector.detect(mp_image)

    if detection_result.pose_landmarks:
        for landmark_list in detection_result.pose_landmarks:
            points = {}
            for idx, landmark in enumerate(landmark_list):
                if landmark.visibility > 0.5:
                    x = int(landmark.x * frame.shape[1])
                    y = int(landmark.y * frame.shape[0])
                    points[idx] = (x, y)

            # Om AI:n ser båda axlarna (11, 12) och båda höfterna (23, 24)
            if all(k in points for k in [11, 12, 23, 24]):
                # Räkna ut mittpunkten för axlar och höfter
                shoulder_mid = (int((points[11][0] + points[12][0]) / 2), int((points[11][1] + points[12][1]) / 2))
                hip_mid = (int((points[23][0] + points[24][0]) / 2), int((points[23][1] + points[24][1]) / 2))
                
                # Räkna ut ryggradsvinkeln
                spine_angle = calculate_spine_angle(shoulder_mid, hip_mid)
                
                # Rita ryggraden som ett tjockt gult streck
                cv2.line(frame, hip_mid, shoulder_mid, (0, 255, 255), 4)
                
                # Skriv ut vinkeln i grader på skärmen (Texten blir grön)
                cv2.putText(frame, f"Ryggvinkel: {spine_angle} deg", (50, 50), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

    # Visa videon
    cv2.imshow("Golf Swing AI - Spine Angle Tracker", frame)

    if cv2.waitKey(30) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()