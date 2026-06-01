from pydobot import Dobot
import time

PORT = 'COM3'

print("Connecting to Dobot...")
device = Dobot(port=PORT, verbose=True)
time.sleep(5)
print("Connected")
print("\nHold the unlock button and move the arm to the position.")
print("Press Enter when ready to read coordinates.")

while True:
    input("\nPress Enter to read current position (Ctrl+C to exit):")
    pose = device.pose()
    print(f"\nCurrent position:")
    print(f"  X: {pose[0]:.1f}")
    print(f"  Y: {pose[1]:.1f}")
    print(f"  Z: {pose[2]:.1f}")
    print(f"  R: {pose[3]:.1f}")
    print("\nCopy these into robot.py:")
    print(f"  HOME_X = {pose[0]:.1f}")
    print(f"  HOME_Y = {pose[1]:.1f}")
    print(f"  Z_DRAW = {pose[2]:.1f}  (if pen is touching paper)")
    print(f"  Z_TRAVEL = {pose[2]:.1f}  (if pen is just lifted)")