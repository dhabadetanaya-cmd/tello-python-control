# Tello Drone Control & Computer Vision Experiments

A Python-based experimental project exploring Wi-Fi drone control, MediaPipe hand-gesture recognition, and vision-based flight commands for the DJI/Ryze Tello drone.

## Project Structure

- **tello.py** - UDP socket communication wrapper for sending SDK commands and receiving responses from the Tello drone.
- **tello_control/**
  - test_tello.py - Basic connection and command verification.
  - hover.py - Takeoff, timed hover, and safe landing routine.
  - flip.py - Experimental flip maneuver script.
- **gesture_control/**
  - hand_landmarker.task - MediaPipe hand landmark detection model.
  - hand_test.py - Real-time webcam hand keypoint tracking.
  - gesture_test.py - Hand gesture recognition logic tested via laptop webcam.
  - gesture_tello.py - Integration script mapping recognized hand gestures to Tello flight commands.

## Testing & Hardware Status

| Module | Status | Notes |
| :--- | :--- | :--- |
| Basic Drone Control (hover.py, test_tello.py) | Tested | Verified Wi-Fi connection, takeoff, hover, and landing on hardware. |
| Hand & Gesture Recognition (hand_test.py, gesture_test.py) | Tested | Verified independently using a laptop webcam and MediaPipe. |
| Gesture-Controlled Flight (gesture_tello.py) | Pending | Code integration complete; live flight validation paused due to missing drone battery. |
| IMU & Live Telemetry | Planned | Future work to log pitch, roll, yaw, and acceleration over UDP. |

## Setup & Usage

1. Clone the repository and enter the folder.
2. Install dependencies: pip install -r requirements.txt
3. Run the webcam gesture test (no drone required): python gesture_control/gesture_test.py
