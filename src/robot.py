import time
from pydobot import Dobot

# Dobot connection settings
PORT = 'COM3'

# drawing heights
Z_DRAW = -79.4
Z_TRAVEL = -74.1
R = -0.5

# home position (centre of paper)
HOME_X = 136.0
HOME_Y = 174.2

def connect():
    import serial
    device = Dobot(port=PORT, verbose=False)
    time.sleep(2)
    device.speed(50, 50)
    print("Dobot connected on COM3")
    return device

def pen_down(device):
    device.move_to(device._get_pose()[0], device._get_pose()[1], Z_DRAW, R, wait=True)

def pen_up(device):
    device.move_to(device._get_pose()[0], device._get_pose()[1], Z_TRAVEL, R, wait=True)

def move_to(device, x, y, draw=False):
    z = Z_DRAW if draw else Z_TRAVEL
    device.move_to(x, y, z, R, wait=True)

def go_home(device):
    move_to(device, HOME_X, HOME_Y, draw=False)

def draw_happy(device):
    print("Drawing happy face...")
    go_home(device)

    # circle outline (8 points approximation)
    points = [
        (136.0, 194.2),
        (146.0, 191.0),
        (152.0, 184.2),
        (152.0, 174.2),
        (146.0, 164.2),
        (136.0, 161.0),
        (126.0, 164.2),
        (120.0, 174.2),
        (120.0, 184.2),
        (126.0, 191.0),
        (136.0, 194.2),
    ]
    move_to(device, points[0][0], points[0][1], draw=False)
    for x, y in points[1:]:
        move_to(device, x, y, draw=True)

    # left eye
    pen_up(device)
    move_to(device, 130.0, 180.0, draw=False)
    move_to(device, 130.0, 180.0, draw=True)
    move_to(device, 130.5, 180.0, draw=True)

    # right eye
    pen_up(device)
    move_to(device, 142.0, 180.0, draw=False)
    move_to(device, 142.0, 180.0, draw=True)
    move_to(device, 142.5, 180.0, draw=True)

    # smile
    pen_up(device)
    move_to(device, 129.0, 171.0, draw=False)
    move_to(device, 129.0, 171.0, draw=True)
    move_to(device, 133.0, 168.0, draw=True)
    move_to(device, 136.0, 167.0, draw=True)
    move_to(device, 139.0, 168.0, draw=True)
    move_to(device, 143.0, 171.0, draw=True)

    pen_up(device)
    go_home(device)
    print("Happy face done")

def draw_sad(device):
    print("Drawing sad face...")
    go_home(device)

    # circle outline
    points = [
        (136.0, 194.2),
        (146.0, 191.0),
        (152.0, 184.2),
        (152.0, 174.2),
        (146.0, 164.2),
        (136.0, 161.0),
        (126.0, 164.2),
        (120.0, 174.2),
        (120.0, 184.2),
        (126.0, 191.0),
        (136.0, 194.2),
    ]
    move_to(device, points[0][0], points[0][1], draw=False)
    for x, y in points[1:]:
        move_to(device, x, y, draw=True)

    # left eye
    pen_up(device)
    move_to(device, 130.0, 180.0, draw=False)
    move_to(device, 130.0, 180.0, draw=True)
    move_to(device, 130.5, 180.0, draw=True)

    # right eye
    pen_up(device)
    move_to(device, 142.0, 180.0, draw=False)
    move_to(device, 142.0, 180.0, draw=True)
    move_to(device, 142.5, 180.0, draw=True)

    # frown
    pen_up(device)
    move_to(device, 129.0, 168.0, draw=False)
    move_to(device, 129.0, 168.0, draw=True)
    move_to(device, 133.0, 171.0, draw=True)
    move_to(device, 136.0, 172.0, draw=True)
    move_to(device, 139.0, 171.0, draw=True)
    move_to(device, 143.0, 168.0, draw=True)

    pen_up(device)
    go_home(device)
    print("Sad face done")

def draw_star(device):
    print("Drawing star...")
    # draw star to the right of the face
    cx, cy = HOME_X + 25, HOME_Y

    points = [
        (cx, cy + 8),
        (cx + 2, cy + 2),
        (cx + 8, cy + 2),
        (cx + 3, cy - 2),
        (cx + 5, cy - 8),
        (cx, cy - 4),
        (cx - 5, cy - 8),
        (cx - 3, cy - 2),
        (cx - 8, cy + 2),
        (cx - 2, cy + 2),
        (cx, cy + 8),
    ]
    move_to(device, points[0][0], points[0][1], draw=False)
    for x, y in points[1:]:
        move_to(device, x, y, draw=True)

    pen_up(device)
    go_home(device)
    print("Star done")

def execute_emotion(sentiment, correct_guess=False):
    device = connect()
    try:
        if sentiment == "positive":
            draw_happy(device)
        elif sentiment == "negative":
            draw_sad(device)
        if correct_guess:
            draw_star(device)
    finally:
        device.close()