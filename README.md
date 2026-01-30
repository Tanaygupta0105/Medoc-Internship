# Medoc-Internship

This repository contains solutions for Backend and AI/ML tracks.

## Structure
- **Backend**: Located in `/backend_opd`. Contains the OPD Token Engine.
- **AI/ML**: Located in `/aiml_face_auth`. Contains the Face Auth & Liveness system.
  - **Spoofing Prevention**: Uses **Eye Aspect Ratio (EAR)** calculation to detect blinking, ensuring the subject is a live person and not a photograph.

## Backend Track
To run the backend simulation:
1. Navigate to `/backend_opd`.
2. Install dependencies: `pip install -r requirements.txt`.
3. Run the server: `uvicorn main:app --reload`.
4. Run the simulation: `python simulation.py`.

## AI/ML Track
To run the face authentication system:
1. Navigate to `/aiml_face_auth`.
2. Install dependencies: `pip install -r requirements.txt`.
   > **Note**: `dlib` requires CMake and C++ build tools. If installation fails, try installing [CMake](https://cmake.org/download/) first.
3. Ensure `shape_predictor_68_face_landmarks.dat` is present.
4. Run: `python attendance.py`.
