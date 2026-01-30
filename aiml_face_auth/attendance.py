import cv2
import face_recognition
import numpy as np
from scipy.spatial import distance
import dlib
import os
import urllib.request

# Ensure dlib shape predictor is available
PREDICTOR_PATH = "shape_predictor_68_face_landmarks.dat"
PREDICTOR_URL = "http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2"

def download_predictor():
    if not os.path.exists(PREDICTOR_PATH):
        print(f"Downloading {PREDICTOR_PATH}... (This might take a while)")
        # Note: This is a compressed file (.bz2), needs decompression.
        # For simplicity in this script, we'll assume the user has the .dat file or we give instructions.
        # But to be helpful, let's try to check if it exists, if not warn the user.
        print("WARNING: shape_predictor_68_face_landmarks.dat not found!")
        print("Please download it from http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2")
        print("Extract it and place it in this directory.")
        return False
    return True

# Liveness: Eye Aspect Ratio (EAR) logic
def eye_aspect_ratio(eye):
    # Calculate vertical distances
    A = distance.euclidean(eye[1], eye[5])
    B = distance.euclidean(eye[2], eye[4])
    # Calculate horizontal distance
    C = distance.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear

def run_attendance_system():
    if not download_predictor():
        return

    detector = dlib.get_frontal_face_detector()
    predictor = dlib.shape_predictor(PREDICTOR_PATH)

    # Load known face (Run this once to encode your own face)
    # my_image = face_recognition.load_image_file("me.jpg")
    # my_encoding = face_recognition.face_encodings(my_image)[0]
    # known_encodings = [my_encoding]
    # known_names = ["Tanay"]
    
    # Placeholder for demo purposes if no image exists
    known_encodings = []
    known_names = []
    
    # Try to load a 'me.jpg' if it exists for testing
    if os.path.exists("me.jpg"):
        try:
             my_image = face_recognition.load_image_file("me.jpg")
             encoding = face_recognition.face_encodings(my_image)
             if len(encoding) > 0:
                 known_encodings.append(encoding[0])
                 known_names.append("User")
                 print("Loaded 'me.jpg'")
        except Exception as e:
            print(f"Error loading me.jpg: {e}")

    video_capture = cv2.VideoCapture(0)
    
    # Indexes for dlib's 68-point model
    (lStart, lEnd) = (42, 48)
    (rStart, rEnd) = (36, 42)
    
    print("Starting video stream...")

    while True:
        ret, frame = video_capture.read()
        if not ret:
            print("Failed to capture video")
            break
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rgb_frame = frame[:, :, ::-1] # BGR to RGB
        
        # 1. Detect Faces
        # Using face_recognition for identification
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        # Using dlib for liveness (blink detection)
        dlib_faces = detector(gray)
        
        liveness_status = "UNKNOWN"
        
        for rect in dlib_faces:
             shape = predictor(gray, rect)
             shape_np = np.array([[p.x, p.y] for p in shape.parts()])
             
             leftEye = shape_np[lStart:lEnd]
             rightEye = shape_np[rStart:rEnd]
             
             leftEAR = eye_aspect_ratio(leftEye)
             rightEAR = eye_aspect_ratio(rightEye)
             
             ear = (leftEAR + rightEAR) / 2.0
             
             if ear < 0.2:
                 liveness_status = "BLINK DETECTED - LIVE"
             else:
                 liveness_status = "EYES OPEN"

             # Draw eye contours
             leftEyeHull = cv2.convexHull(leftEye)
             rightEyeHull = cv2.convexHull(rightEye)
             cv2.drawContours(frame, [leftEyeHull], -1, (0, 255, 0), 1)
             cv2.drawContours(frame, [rightEyeHull], -1, (0, 255, 0), 1)

        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            # 2. Identify
            name = "Unknown"
            if known_encodings:
                matches = face_recognition.compare_faces(known_encodings, face_encoding)
                if True in matches:
                    name = known_names[0] # Simple match

            # Draw Box
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
            cv2.putText(frame, f"{name} - {liveness_status}", (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)

        cv2.imshow('Video', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    video_capture.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_attendance_system()
