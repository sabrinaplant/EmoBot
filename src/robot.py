import time
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pydobot import Dobot

# connection settings
PORT = 'COM3'

# calibrated drawing heights - update these each session using calibrate.py
HOME_X = 273.5
HOME_Y = 0.0
Z_DRAW = -51.0
Z_TRAVEL = -45.1
R = 0.0

# letter size and spacing between letter and smiley
SCALE = 1.0
LETTER_SPACING = 17

def connect():
    # connect to dobot and wait for it to settle before sending commands
    device = Dobot(port=PORT, verbose=False)
    time.sleep(4)
    device.speed(50, 50)
    print("Dobot connected on COM3")
    return device

def move_to(device, x, y, draw=False):
    # move arm to position, pen down if drawing, pen up if travelling
    z = Z_DRAW if draw else Z_TRAVEL
    device.move_to(x, y, z, R, wait=True)
    time.sleep(0.2)

def go_home(device):
    # return arm to home position after drawing
    move_to(device, HOME_X, HOME_Y, draw=False)

def draw_lines(device, lines, offset_x=0, offset_y=0):
    # draw a series of line segments
    # hx and hy are swapped to correct for dobot coordinate orientation
    for (hx1, hy1), (hx2, hy2) in lines:
        x1 = HOME_X + offset_x + (hy1 * SCALE)
        y1 = HOME_Y + offset_y + (hx1 * SCALE)
        x2 = HOME_X + offset_x + (hy2 * SCALE)
        y2 = HOME_Y + offset_y + (hx2 * SCALE)
        move_to(device, x1, y1, draw=False)
        move_to(device, x1, y1, draw=True)
        move_to(device, x2, y2, draw=True)
    move_to(device, HOME_X + offset_x, HOME_Y + offset_y, draw=False)

def draw_H(device, offset_x=0, offset_y=0):
    # H = happy
    # 3 strokes: left vertical, right vertical, crossbar
    lines = [
        ((4, -12), (4, 9)),
        ((18, -12), (18, 9)),
        ((3, -2), (19, -2)),
    ]
    draw_lines(device, lines, offset_x, offset_y)
    print("Drew H")

def draw_S(device, offset_x=0, offset_y=0):
    # S = sad
    # drawn as one continuous stroke to avoid pen lifting between segments
    scale = SCALE
    lines = [
        ((17, -9), (15, -11)),
        ((15, -11), (12, -12)),
        ((12, -12), (8, -12)),
        ((8, -12), (5, -11)),
        ((5, -11), (3, -9)),
        ((3, -9), (3, -7)),
        ((3, -7), (4, -5)),
        ((4, -5), (5, -4)),
        ((5, -4), (7, -3)),
        ((7, -3), (13, -1)),
        ((13, -1), (15, 0)),
        ((15, 0), (16, 1)),
        ((16, 1), (17, 3)),
        ((17, 3), (17, 6)),
        ((17, 6), (15, 8)),
        ((15, 8), (12, 9)),
        ((12, 9), (8, 9)),
        ((8, 9), (5, 8)),
        ((5, 8), (3, 6)),
    ]
    last_x, last_y = None, None
    for (hx1, hy1), (hx2, hy2) in lines:
        x1 = HOME_X + offset_x + (hy1 * scale)
        y1 = HOME_Y + offset_y + (hx1 * scale)
        x2 = HOME_X + offset_x + (hy2 * scale)
        y2 = HOME_Y + offset_y + (hx2 * scale)
        # only lift pen if next segment doesnt connect to current endpoint
        if last_x is None or abs(x1 - last_x) > 0.5 or abs(y1 - last_y) > 0.5:
            move_to(device, x1, y1, draw=False)
        move_to(device, x1, y1, draw=True)
        move_to(device, x2, y2, draw=True)
        last_x, last_y = x2, y2
    move_to(device, HOME_X + offset_x, HOME_Y + offset_y, draw=False)
    print("Drew S")

def draw_A(device, offset_x=0, offset_y=0):
    # A = angry
    # 3 strokes: left diagonal, right diagonal, crossbar
    lines = [
        ((9, -12), (1, 9)),
        ((9, -12), (17, 9)),
        ((3, 2), (15, 2)),
    ]
    draw_lines(device, lines, offset_x, offset_y)
    print("Drew A")

def draw_F(device, offset_x=0, offset_y=0):
    # F = fearful
    # 3 strokes: vertical, top bar, middle bar
    lines = [
        ((4, -12), (4, 9)),
        ((4, -12), (17, -12)),
        ((4, -2), (12, -2)),
    ]
    draw_lines(device, lines, offset_x, offset_y)
    print("Drew F")

def draw_smiley(device, offset_x=0, offset_y=0):
    # eyes using hershey colon coordinates, split into left and right
    left_eye = [
        ((-4, -3), (-5, -2)),
        ((-5, -2), (-4, -1)),
        ((-4, -1), (-3, -2)),
        ((-3, -2), (-4, -3)),
    ]
    draw_lines(device, left_eye, offset_x, offset_y)

    right_eye = [
        ((4, -3), (3, -2)),
        ((3, -2), (4, -1)),
        ((4, -1), (5, -2)),
        ((5, -2), (4, -3)),
    ]
    draw_lines(device, right_eye, offset_x, offset_y)

    # continuous smile curve
    smile = [
        ((-7, 2), (-3, 6)),
        ((-3, 6), (0, 7)),
        ((0, 7), (3, 6)),
        ((3, 6), (7, 2)),
    ]

    last_x, last_y = None, None
    for (hx1, hy1), (hx2, hy2) in smile:
        x1 = HOME_X + offset_x + (hy1 * SCALE)
        y1 = HOME_Y + offset_y + (hx1 * SCALE)
        x2 = HOME_X + offset_x + (hy2 * SCALE)
        y2 = HOME_Y + offset_y + (hx2 * SCALE)
        if last_x is None or abs(x1 - last_x) > 0.5 or abs(y1 - last_y) > 0.5:
            move_to(device, x1, y1, draw=False)
        move_to(device, x1, y1, draw=True)
        move_to(device, x2, y2, draw=True)
        last_x, last_y = x2, y2

    move_to(device, HOME_X + offset_x, HOME_Y + offset_y, draw=False)

def do_happy_movement(device):
    # fast bouncy up and down to express happiness
    print("Doing happy movement...")
    device.speed(80, 80)
    for _ in range(2):
        device.move_to(HOME_X, HOME_Y, Z_TRAVEL - 10, R, wait=True)
        device.move_to(HOME_X, HOME_Y, Z_TRAVEL + 10, R, wait=True)
    device.speed(50, 50)

def do_sad_movement(device):
    # slow drooping downward movement to express sadness
    print("Doing sad movement...")
    device.speed(20, 20)
    device.move_to(HOME_X, HOME_Y, Z_TRAVEL - 5, R, wait=True)
    device.move_to(HOME_X, HOME_Y, Z_TRAVEL - 15, R, wait=True)
    device.speed(50, 50)

def do_angry_movement(device):
    # fast aggressive side to side shake to express anger
    print("Doing angry movement...")
    device.speed(90, 90)
    for _ in range(2):
        device.move_to(HOME_X - 15, HOME_Y, Z_TRAVEL, R, wait=True)
        device.move_to(HOME_X + 15, HOME_Y, Z_TRAVEL, R, wait=True)
    device.speed(50, 50)

def do_fearful_movement(device):
    # small trembling movements to express fear
    print("Doing fearful movement...")
    device.speed(30, 30)
    for _ in range(2):
        device.move_to(HOME_X + 3, HOME_Y + 3, Z_TRAVEL, R, wait=True)
        device.move_to(HOME_X - 3, HOME_Y - 3, Z_TRAVEL, R, wait=True)
        device.move_to(HOME_X + 3, HOME_Y - 3, Z_TRAVEL, R, wait=True)
        device.move_to(HOME_X - 3, HOME_Y + 3, Z_TRAVEL, R, wait=True)
    device.speed(50, 50)

def execute_emotion(sentiment, correct_guess=False):
    device = connect()
    try:
        time.sleep(2)
        if sentiment == 'happy':
            draw_H(device)
            if correct_guess:
                time.sleep(1)
                draw_smiley(device, offset_x=LETTER_SPACING)
            do_happy_movement(device)
        elif sentiment == 'sad':
            draw_S(device)
            if correct_guess:
                time.sleep(1)
                draw_smiley(device, offset_x=LETTER_SPACING)
            do_sad_movement(device)
        elif sentiment == 'angry':
            draw_A(device)
            if correct_guess:
                time.sleep(1)
                draw_smiley(device, offset_x=LETTER_SPACING)
            do_angry_movement(device)
        elif sentiment == 'fearful':
            draw_F(device)
            if correct_guess:
                time.sleep(1)
                draw_smiley(device, offset_x=LETTER_SPACING)
            do_fearful_movement(device)
        go_home(device)
    finally:
        device.close()