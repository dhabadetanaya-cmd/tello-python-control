from tello import *
import time

try:
    print("Connecting...")
    start()

    print("Battery:", get_battery(), "%")

    print("Taking off...")
    takeoff()

    print("Hovering for 3 seconds...")
    time.sleep(3)

    print("Landing...")
    land()

except KeyboardInterrupt:
    print("\nCtrl+C detected! Landing...")
    land()

except Exception as e:
    print("Error:", e)
    print("Attempting to land...")
    land()

print("Flight complete.")