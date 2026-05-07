#!/usr/bin/env pybricks-micropython
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port
# Initialize the EV3 brick.
ev3 = EV3Brick()
# Initialize a motor at port B.
test_motor = Motor(Port.B)
# Play a sound.
ev3.speaker.beep()
# Run the motor up to 500 degrees per second. To a target angle of 90 degrees.
test_motor.run_target(500, 90)
# Play another beep sound.
ev3.speaker.beep(1000, 500)




# Sanftes Beschleunigen
def speed_up(robot, target_speed, step=100):
    current_speed = 0
    while current_speed < target_speed:
        current_speed += step
        print("Beschleunigen auf:", current_speed)
        robot.drive(current_speed, 0)
        wait(50)

# Sanftes Bremsen
def slow_down(robot, step=100):
    current_speed = robot.speed()
    while current_speed > 0:
        current_speed -= step
        print("Bremsen auf:", current_speed)
        robot.drive(current_speed, 0)
        wait(50)
    robot.stop()
    print("Roboter gestoppt")




# Linienfolger
def follow_line():
    while True:
        reflection = color_sensor.reflection()
        print("Helligkeit:", reflection)

        if reflection < 30:
            steering_motor.run_target(200, -20)
        else:
            steering_motor.run_target(200, 20)

        wait(50)

if Button.CENTER in buttons:
print("Linienfolger aktivieren")
follow_line()


    # Distanz messen
    distance = ir_sensor.distance()
    print("Entfernung: {} cm".format(distance))

    if distance < 30:
        print("Hindernis erkannt – bremsen")
        slow_down(robot)
    else:
        print("Fahre geradeaus mit 500 mm/s")
        robot.drive(500, 0)





        # Sanftes Beschleunigen
def speed_up(robot, target_speed, step=100):
    current_speed = 0
    while current_speed < target_speed:
        current_speed += step
        print("Beschleunigen auf:", current_speed)
        robot.drive(current_speed, 0)
        wait(50)

# Sanftes Bremsen
def slow_down(robot, step=100):
    current_speed = robot.speed()
    while current_speed > 0:
        current_speed -= step
        print("Bremsen auf:", current_speed)
        robot.drive(current_speed, 0)
        wait(50)
    robot.stop()
    print("Roboter gestoppt")



     # Distanz messen
    distance = ir_sensor.distance()
    print("Entfernung: {} cm".format(distance))

    if distance < 30:
        print("Hindernis erkannt bremsen")
        slow_down(robot)
    else:
        print("Fahre geradeaus mit 500 mm/s")
        robot.drive(500, 0)