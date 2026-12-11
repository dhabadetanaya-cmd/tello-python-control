import cv2
import mediapipe as mp
import math

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


# --------------------------------------------------
# MediaPipe Hand Landmarker
# --------------------------------------------------

MODEL_PATH = "hand_landmarker.task"

base_options = python.BaseOptions(
    model_asset_path=MODEL_PATH
)

options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=1,
    min_hand_detection_confidence=0.7,
    min_hand_presence_confidence=0.7,
    min_tracking_confidence=0.7
)

detector = vision.HandLandmarker.create_from_options(options)


# --------------------------------------------------
# Webcam
# --------------------------------------------------

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Could not open webcam.")
    exit()

print("Gesture detection started.")
print("Press Q to quit.")


# --------------------------------------------------
# Distance helper
# --------------------------------------------------

def distance(a, b):
    return math.sqrt(
        (a.x - b.x) ** 2 +
        (a.y - b.y) ** 2
    )


# --------------------------------------------------
# Gesture recognition
# --------------------------------------------------

def get_gesture(hand):

    # MediaPipe landmarks
    wrist = hand[0]

    thumb_tip = hand[4]
    thumb_ip = hand[3]

    index_tip = hand[8]
    index_pip = hand[6]

    middle_tip = hand[12]
    middle_pip = hand[10]

    ring_tip = hand[16]
    ring_pip = hand[14]

    pinky_tip = hand[20]
    pinky_pip = hand[18]


    # ----------------------------------------------
    # Check which fingers are extended
    # ----------------------------------------------

    index_open = distance(index_tip, wrist) > distance(index_pip, wrist) * 1.15
    middle_open = distance(middle_tip, wrist) > distance(middle_pip, wrist) * 1.15
    ring_open = distance(ring_tip, wrist) > distance(ring_pip, wrist) * 1.15
    pinky_open = distance(pinky_tip, wrist) > distance(pinky_pip, wrist) * 1.15


    # ----------------------------------------------
    # PEACE = index + middle only
    # ----------------------------------------------

    if index_open and middle_open and not ring_open and not pinky_open:
        return "TAKEOFF"


    # ----------------------------------------------
    # OPEN PALM
    # ----------------------------------------------

    if index_open and middle_open and ring_open and pinky_open:
        return "HOVER"


    # ----------------------------------------------
    # FIST
    # ----------------------------------------------

    if not index_open and not middle_open and not ring_open and not pinky_open:
        return "LAND"


    # ----------------------------------------------
    # One-finger directional gestures
    # ----------------------------------------------

    if index_open and not middle_open and not ring_open and not pinky_open:

        # Direction based on index finger position
        dx = index_tip.x - wrist.x
        dy = index_tip.y - wrist.y

        # Horizontal movement
        if abs(dx) > abs(dy):

            if dx < -0.15:
                return "LEFT"

            elif dx > 0.15:
                return "RIGHT"

        # Vertical movement
        else:

            if dy < -0.15:
                return "UP"

            elif dy > 0.15:
                return "DOWN"


    return "UNKNOWN"


# --------------------------------------------------
# Main loop
# --------------------------------------------------

while True:

    success, frame = cap.read()

    if not success:
        print("Could not read webcam.")
        break


    # Mirror view
    frame = cv2.flip(frame, 1)


    # Convert BGR → RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)


    # MediaPipe image
    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )


    # Detect hand
    results = detector.detect(mp_image)


    gesture = "NO HAND"


    if results.hand_landmarks:

        hand = results.hand_landmarks[0]

        gesture = get_gesture(hand)


        # Draw landmarks
        h, w, _ = frame.shape

        for landmark in hand:

            x = int(landmark.x * w)
            y = int(landmark.y * h)

            cv2.circle(
                frame,
                (x, y),
                5,
                (0, 255, 0),
                -1
            )


        # Draw connections
        connections = [
            (0,1), (1,2), (2,3), (3,4),
            (0,5), (5,6), (6,7), (7,8),
            (5,9), (9,10), (10,11), (11,12),
            (9,13), (13,14), (14,15), (15,16),
            (13,17), (17,18), (18,19), (19,20),
            (0,17)
        ]

        for start, end in connections:

            x1 = int(hand[start].x * w)
            y1 = int(hand[start].y * h)

            x2 = int(hand[end].x * w)
            y2 = int(hand[end].y * h)

            cv2.line(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )


    # --------------------------------------------------
    # Display gesture
    # --------------------------------------------------

    cv2.rectangle(
        frame,
        (10, 10),
        (400, 80),
        (0, 0, 0),
        -1
    )

    cv2.putText(
        frame,
        "GESTURE: " + gesture,
        (20, 60),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )


    cv2.imshow(
        "Tello Gesture Test - NO DRONE",
        frame
    )


    # Q = quit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


# --------------------------------------------------
# Cleanup
# --------------------------------------------------

cap.release()
detector.close()
cv2.destroyAllWindows()