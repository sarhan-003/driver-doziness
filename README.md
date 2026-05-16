# Driver Drowsiness Detection and Alert System

A real-time AI-powered computer vision system that detects driver drowsiness and distraction using a webcam. It tracks eye closure (EAR), yawning (MAR), and head pose to calculate a fatigue score and issue timely alerts.

## Features
- **Real-Time Webcam Monitoring**: Processes video feed dynamically.
- **Eye Closure Detection (EAR)**: Uses the Eye Aspect Ratio to detect blinks and prolonged eye closure.
- **Yawning Detection (MAR)**: Uses the Mouth Aspect Ratio to detect yawns.
- **Distraction Detection**: Uses Head Pose Estimation (Pitch, Yaw, Roll) to determine if the driver is looking away.
- **Fatigue Scoring System**: Aggregates all metrics into a continuous score.
- **Audio & Visual Alerts**: Sounds a critical alarm when the driver is drowsy, and provides voice warnings ("Wake up", "Keep your eyes on the road").
- **Modern Dark UI**: Beautiful dashboard built with CustomTkinter.
- **Event Logging**: Saves all alerts and fatigue scores to `data/logs.csv`.
- **Screenshot Capture**: Automatically saves a picture when drowsiness is detected in `data/screenshots/`.

## Architecture
- **Detector Module**: Contains individual detectors for Faces, Eyes, Yawning, and Head Pose using `mediapipe` Face Mesh.
- **GUI Module**: Contains the CustomTkinter dashboard.
- **Utils Module**: Handles configuration, alarms (Pygame/Pyttsx3), and CSV logging.
- **Main Loop**: Ties the threaded webcam feed with the inference models and updates the GUI asynchronously.

## EAR & MAR Formula
- **Eye Aspect Ratio (EAR)**: Calculates the ratio of distances between the vertical eye landmarks and the horizontal eye landmarks. A falling EAR indicates closing eyes.
- **Mouth Aspect Ratio (MAR)**: Calculates the ratio of the vertical distance between upper and lower lips to the horizontal distance between the mouth corners.

## Installation Steps
1. Make sure Python 3.8+ is installed.
2. Open a terminal in the project directory.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python main.py
   ```

## Usage
1. Click **Start Camera** in the UI.
2. Allow the camera to focus on your face.
3. Adjust the Sensitivity sliders on the right if needed (e.g. if you wear glasses or the lighting is poor).
4. Test by closing your eyes, yawning, or turning your head away from the camera.

## Future Improvements
- Deep Learning-based Eye State Classification (CNN).
- Night Mode optimization using Infrared camera feeds.
- SMS/Telegram alerts to emergency contacts.
