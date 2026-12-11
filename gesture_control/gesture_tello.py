import cv2
import mediapipe as mp
import math
import time
import threading

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from tello import *


# ============================================================
# SETTINGS
# ============================================================

MOVE_DISTANCE = 5
COMMAND_COOLDOWN = 1.5

# Process MediaPipe every N frames
DETECTION_SKIP = 2


# ============================================================
# MediaPipe
# ============================================================

MODEL_PATH = "hand_landmarker.task"

base_options = python.BaseOptions(
    model_asset_path=MODEL_PATH
)

options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=1,
    min_hand_detection_confidence=0.6,
    min_hand_presence_confidence=0.6,
    min_tracking_confidence=0.6
)

detector = vision.HandLandmarker.create_from_options(options)


# ============================================================
# Webcam
# ============================================================

cap = cv2.VideoCapture(0)

# Smaller resolution = much less processing
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    print("Could not open webcam")
    detector.close()
    exit()


# ============================================================
# Tello
# ============================================================

print("Connecting to Tello...")

start()

time.sleep(1)

print("Battery:", get_battery(), "%")


# ============================================================
# State
# ============================================================

flying = False

last_gesture = "NO HAND"
stable_gesture = "NO HAND"

gesture_start_time = time.time()

last_command_time = 0

frame_counter = 0

command_lock = threading.Lock()

drone_busy = False


# ============================================================
# Distance
# ============================================================

def distance(a, b):

    return math.sqrt(
        (a.x - b.x) ** 2 +
        (a.y - b.y) ** 2
    )


# ============================================================
# Gesture detection
# ============================================================

def get_gesture(hand):

    wrist = hand[0]

    index_tip = hand[8]
    index_pip = hand[6]

    middle_tip = hand[12]
    middle_pip = hand[10]

    ring_tip = hand[16]
    ring_pip = hand[14]

    pinky_tip = hand[20]
    pinky_pip = hand[18]


    index_open = (
        distance(index_tip, wrist)
        > distance(index_pip, wrist) * 1.15
    )

    middle_open = (
        distance(middle_tip, wrist)
        > distance(middle_pip, wrist) * 1.15
    )

    ring_open = (
        distance(ring_tip, wrist)
        > distance(ring_pip, wrist) * 1.15
    )

    pinky_open = (
        distance(pinky_tip, wrist)
        > distance(pinky_pip, wrist) * 1.15
    )


    # Peace
    if (
        index_open
        and middle_open
        and not ring_open
        and not pinky_open
    ):
        return "TAKEOFF"


    # Open palm
    if (
        index_open
        and middle_open
        and ring_open
        and pinky_open
    ):
        return "HOVER"


    # Fist
    if (
        not index_open
        and not middle_open
        and not ring_open
        and not pinky_open
    ):
        return "LAND"


    # One finger
    if (
        index_open
        and not middle_open
        and not ring_open
        and not pinky_open
    ):

        dx = index_tip.x - wrist.x
        dy = index_tip.y - wrist.y


        if abs(dx) > abs(dy):

            if dx < -0.15:
                return "LEFT"

            if dx > 0.15:
                return "RIGHT"


        else:

            if dy < -0.15:
                return "UP"

            if dy > 0.15:
                return "DOWN"


    return "UNKNOWN"


# ============================================================
# Drone command worker
# ============================================================

def drone_command(command):

    global flying
    global drone_busy

    with command_lock:

        drone_busy = True

        try:

            if command == "TAKEOFF":

                if not flying:

                    print(">>> TAKEOFF")

                    takeoff()

                    flying = True


            elif command == "LAND":

                if flying:

                    print(">>> LAND")

                    land()

                    flying = False


            elif command == "LEFT":

                if flying:

                    print(">>> LEFT 5 cm")

                    left(MOVE_DISTANCE)


            elif command == "RIGHT":

                if flying:

                    print(">>> RIGHT 5 cm")

                    right(MOVE_DISTANCE)


            elif command == "UP":

                if flying:

                    print(">>> UP 5 cm")

                    up(MOVE_DISTANCE)


            elif command == "DOWN":

                if flying:

                    print(">>> DOWN 5 cm")

                    down(MOVE_DISTANCE)


            elif command == "HOVER":

                # No movement command.
                pass


        except Exception as e:

            print("Drone command error:", e)


        finally:

            drone_busy = False


# ============================================================
# Send command without freezing webcam
# ============================================================

def send_command(command):

    global last_command_time

    current_time = time.time()

    if current_time - last_command_time < COMMAND_COOLDOWN:
        return

    if drone_busy:
        return

    last_command_time = current_time

    threading.Thread(
        target=drone_command,
        args=(command,),
        daemon=True
    ).start()


# ============================================================
# Main loop
# ============================================================

print()
print("======================================")
print("      TELLO GESTURE CONTROL")
print("======================================")
print()
print("PEACE       = TAKEOFF")
print("UP          = UP")
print("DOWN        = DOWN")
print("LEFT        = LEFT")
print("RIGHT       = RIGHT")
print("OPEN PALM   = HOVER")
print("FIST        = LAND")
print("Q           = LAND + EXIT")
print()


try:

    while True:

        success, frame = cap.read()

        if not success:
            continue


        frame = cv2.flip(frame, 1)

        frame_counter += 1


        # ----------------------------------------------------
        # Run MediaPipe only every few frames
        # ----------------------------------------------------

        if frame_counter % DETECTION_SKIP == 0:

            rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb
            )

            results = detector.detect(mp_image)


            gesture = "NO HAND"


            if results.hand_landmarks:

                hand = results.hand_landmarks[0]

                gesture = get_gesture(hand)

                h, w, _ = frame.shape


                # Draw landmarks

                for landmark in hand:

                    x = int(landmark.x * w)
                    y = int(landmark.y * h)

                    cv2.circle(
                        frame,
                        (x, y),
                        4,
                        (0, 255, 0),
                        -1
                    )


                connections = [
                    (0,1), (1,2), (2,3), (3,4),
                    (0,5), (5,6), (6,7), (7,8),
                    (5,9), (9,10), (10,11), (11,12),
                    (9,13), (13,14), (14,15), (15,16),
                    (13,17), (17,18), (18,19), (19,20),
                    (0,17)
                ]


                for a, b in connections:

                    x1 = int(hand[a].x * w)
                    y1 = int(hand[a].y * h)

                    x2 = int(hand[b].x * w)
                    y2 = int(hand[b].y * h)

                    cv2.line(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )


            # ------------------------------------------------
            # Gesture stability
            # ------------------------------------------------

            if gesture == last_gesture:

                if time.time() - gesture_start_time > 0.25:

                    stable_gesture = gesture

            else:

                last_gesture = gesture

                gesture_start_time = time.time()


            # ------------------------------------------------
            # Send command
            # ------------------------------------------------

            if stable_gesture not in [
                "NO HAND",
                "UNKNOWN",
                "HOVER"
            ]:

                send_command(stable_gesture)


        # ----------------------------------------------------
        # Display
        # ----------------------------------------------------

        cv2.rectangle(
            frame,
            (10, 10),
            (450, 100),
            (0, 0, 0),
            -1
        )

        cv2.putText(
            frame,
            "GESTURE: " + stable_gesture,
            (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        status = "FLYING" if flying else "LANDED"

        cv2.putText(
            frame,
            "DRONE: " + status,
            (20, 82),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )


        cv2.imshow(
            "Tello Gesture Control",
            frame
        )


        # ----------------------------------------------------
        # Q
        # ----------------------------------------------------

        if cv2.waitKey(1) & 0xFF == ord("q"):

            print("Q pressed.")

            if flying:

                print("Landing...")

                land()

                flying = False

            break


except KeyboardInterrupt:

    print("Ctrl+C")


finally:

    if flying:

        try:
            land()
        except:
            pass

    cap.release()

    detector.close()

    cv2.destroyAllWindows()

    print("Program ended.")