from tello import *

start()

print("Connected to Tello!")

battery = get_battery()
print("Battery:", battery, "%")