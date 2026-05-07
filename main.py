#!/usr/bin/env pybricks-micropython
from pybricks.ev3devices import Motor, InfraredSensor, ColorSensor, TouchSensor
from pybricks.parameters import Port, Button, Direction
from pybricks.hubs import EV3Brick
from pybricks.tools import wait
from pybricks.robotics import DriveBase
from pybricks.messaging import BluetoothMailboxClient, BluetoothMailboxServer, TextMailbox

# EV3-Brick initialisieren
ev3 = EV3Brick()

# Bluetooth-Client initialisieren
client = BluetoothMailboxClient()
mbox = TextMailbox('main', client)

# Mit zweitem EV3 verbinden
SERVER_NAME = 'EV3_2' 
print("Verbinde mit", SERVER_NAME)
client.connect(SERVER_NAME)
print("Verbunden mit zweitem Hub!")

# Motoren initialisieren
steering_motor = Motor(Port.A)
left_motor = Motor(Port.B, positive_direction=Direction.COUNTERCLOCKWISE)
right_motor = Motor(Port.C, positive_direction=Direction.COUNTERCLOCKWISE)

# Sensoren initialisieren
ir_sensor = InfraredSensor(Port.S4)
color_sensor = ColorSensor(Port.S1)

# DriveBase initialisieren
robot = DriveBase(left_motor, right_motor, wheel_diameter=110, axle_track=230)

# Fahreinstellungen
robot.settings(straight_speed=1000)

WHITE_THRESHOLD = 30

# Kalibrierung des Lenkmotors
def calibrate_steering():
    steering_motor.run_until_stalled(-600, duty_limit=50)
    wait(1000)
    left_limit = steering_motor.angle()
    print("Linker Lenkanschlag:", left_limit)

    steering_motor.run_until_stalled(600, duty_limit=50)
    wait(1000)
    right_limit = steering_motor.angle()
    print("Rechter Lenkanschlag:", right_limit)
    
    global middle_position
    global left_position
    global right_position
    middle_position = (left_limit + right_limit) // 2
    left_position = (middle_position - 80)
    right_position = (middle_position + 80)
    print("Mittelstellung:", middle_position)

    steering_motor.run_target(500, middle_position)
    wait(500)

calibrate_steering()

def update_speed(target_speed, step=40):
    global current_speed
    if current_speed < target_speed:
        current_speed += step
        if current_speed > target_speed:
            current_speed = target_speed
    elif current_speed > target_speed:
        current_speed -= step
        if current_speed < target_speed:
            current_speed = target_speed
    robot.drive(current_speed, 0)

current_speed = 0
target_speed = 0

line_follower_active = False
beacon_pressed = False

while True:
    if mbox.wait(10):
        msg = mbox.read()
        print("Empfangen:", msg)
        if msg == "STOP_SIGNAL":
            robot.stop()
            line_follower_active = False
            continue

    buttons = ir_sensor.buttons(channel=1)
    print("Gedrückte Tasten:", buttons)

    distance = ir_sensor.distance()
    print("Abstand (cm):", distance)

    if Button.BEACON in buttons and not beacon_pressed:
        line_follower_active = not line_follower_active
    beacon_pressed = Button.BEACON in buttons

    # Kommunikation mit dem zweiten EV3
    if line_follower_active:
        mbox.send("LINE_FOLLOW_ON")
    else:
        mbox.send("LINE_FOLLOW_OFF")

    if line_follower_active:
        if distance < 30:
            print("Ausweichmanöver")

            steering_motor.run_target(500, left_position)
            robot.drive(150, 0)
            wait(800)
            robot.stop()

            steering_motor.run_target(500, right_position)
            robot.drive(150, 0)

            while True:
                reflection = color_sensor.reflection()
                print("Reflexion:", reflection)
                if reflection < WHITE_THRESHOLD:
                    print("Linie Gefunden!")
                    break
                wait(100)

            print("While True verlassen.")

            robot.stop()
            steering_motor.run_target(500, middle_position)
            wait(300)

        else:
            target_speed = 200
            reflection = color_sensor.reflection()
            print("Weisswert:", reflection)
            if reflection < WHITE_THRESHOLD:
                steering_motor.run_target(500, right_position)
            else:
                steering_motor.run_target(500, left_position)

    else:
        if distance < 30:
            target_speed = 0
        else:
            if Button.RIGHT_UP in buttons:
                target_speed = 500
            elif Button.RIGHT_DOWN in buttons:
                target_speed = -500
            else:   
                target_speed = 0

            if Button.LEFT_UP in buttons:
                steering_motor.run_target(500, right_position)
            elif Button.LEFT_DOWN in buttons:
                steering_motor.run_target(500, left_position)
            else:
                steering_motor.run_target(500, middle_position)

    update_speed(target_speed)
    wait(100)
