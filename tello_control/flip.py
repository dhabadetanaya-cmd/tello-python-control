from tello import *
import time

try:
    print("Connecting to Tello...")
    start()

    battery = get_battery()
    print("Battery:", battery, "%")

    if battery < 50:
        print("Battery too low for flip!")
        exit()

    print("Taking off...")
    takeoff()

    time.sleep(3)

    print("Climbing to approximately 1 meter...")
    up(100)

    time.sleep(3)

    print("Hovering...")
    time.sleep(3)

    print("FLIPPING RIGHT!")

    # Correct function for this Tello library
    flip_right()

    print("Flip command sent.")

    time.sleep(5)

    print("Back to normal flight...")
    time.sleep(2)

    print("Landing...")
    land()

    print("Flight complete!")

except KeyboardInterrupt:

    print("\nCtrl+C detected!")

    try:
        land()
    except:
        pass

except Exception as e:

    print("ERROR:", e)

    try:
        land()
    except:
        pass