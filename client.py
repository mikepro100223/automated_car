#!/usr/bin/env pybricks-micropython
from pybricks.ev3devices import Motor, InfraredSensor, ColorSensor, TouchSensor
from pybricks.parameters import Port, Button, Direction, Stop
from pybricks.hubs import EV3Brick
from pybricks.tools import wait
from pybricks.robotics import DriveBase
from pybricks.messaging import BluetoothMailboxClient, BluetoothMailboxServer, TextMailbox

ARM_SPEED_FAST = 800
ARM_SPEED_SLOW = 200

ROTATE_LEFT_POS = -30
ROTATE_CENTER_POS = 0
ROTATE_RIGHT_POS = 30
ROTATE_BACK_POS = 180

LIFT_UP_POS = 55
LIFT_DOWN_POS = -10

GRAB_OPEN_POS = 0
GRAB_CLOSE_POS = -90

# EV3-Brick initialisieren
ev3 = EV3Brick()

# Server starten
server = BluetoothMailboxServer()
mbox = TextMailbox('main', server)
print("Warte auf Verbindung...")
server.wait_for_connection()
print("Verbindung hergestellt!")

# Motoren initialisieren
rotation_motor = Motor(Port.A)
lift_motor = Motor(Port.B)
grab_motor = Motor(Port.C)

# Sensoren initialisieren
touch_left = TouchSensor(Port.S1)
touch_mid = TouchSensor(Port.S2)
touch_right = TouchSensor(Port.S3)

line_follow_mode = False
last_button_pressed = "0"


def smooth_rotate(motor, target_position):
    current_pos = motor.angle()
    distance = abs(target_position - current_pos)
    
    decel_distance = distance * 0.2
    decel_point = target_position - decel_distance if target_position > current_pos else target_position + decel_distance
    
    motor.run_target(ARM_SPEED_FAST, decel_point, then=Stop.HOLD, wait=True)
    
    motor.run_target(ARM_SPEED_SLOW, target_position, then=Stop.HOLD, wait=True)


def run_pick_sequence(target: str) -> None:
    if target == "LEFT":
        smooth_rotate(rotation_motor, ROTATE_LEFT_POS)
    elif target == "CENTER":
        smooth_rotate(rotation_motor, ROTATE_CENTER_POS)
    elif target == "RIGHT":
        smooth_rotate(rotation_motor, ROTATE_RIGHT_POS)

    lift_motor.run_target(ARM_SPEED_FAST, LIFT_DOWN_POS, then=Stop.BRAKE)
    grab_motor.run_target(ARM_SPEED_FAST, GRAB_CLOSE_POS, then=Stop.BRAKE)
    wait(300)
    lift_motor.run_target(ARM_SPEED_FAST, LIFT_UP_POS, then=Stop.BRAKE)

    smooth_rotate(rotation_motor, ROTATE_BACK_POS)
    grab_motor.run_target(ARM_SPEED_FAST, GRAB_OPEN_POS, then=Stop.BRAKE)
    wait(200)
    smooth_rotate(rotation_motor, ROTATE_CENTER_POS)

# Kommunikation mit dem ersten EV3
while True:
    if mbox.wait(10):
        msg = mbox.read()
        print("Empfangen:", msg)

        if msg == "LINE_FOLLOW_ON":
            line_follow_mode = True
            print("Linienfolger aktiviert")

        elif msg == "LINE_FOLLOW_OFF":
            line_follow_mode = False
            print("Linienfolger deaktiviert")


    if line_follow_mode:
        if touch_left.pressed():
            last_button_pressed = "1"
            mbox.send("STOP_SIGNAL")
            line_follow_mode = False
            wait(1000)
            run_pick_sequence("LEFT")

        elif touch_mid.pressed():
            last_button_pressed = "2"
            mbox.send("STOP_SIGNAL")
            line_follow_mode = False
            wait(1000)
            run_pick_sequence("CENTER")

        elif touch_right.pressed():
            last_button_pressed = "3"
            mbox.send("STOP_SIGNAL")
            line_follow_mode = False
            wait(1000)
            run_pick_sequence("RIGHT")

    print("Letzte Taste:", last_button_pressed)
    mbox.send(last_button_pressed)