# Pybricks MicroPython 2.x for EV3. Requires installed Pybricks firmware/SD card.
# Adult operation only. Check clearance and free rotation before running.
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port, Button
from pybricks.tools import wait

ev3 = EV3Brick()
motor = Motor(Port.A)
speed = 45  # degrees/second, NOT percent power
# A brief run only after the adult presses the center button.
ev3.screen.print('A: 45 deg/s')
ev3.screen.print('CENTER = run')
while Button.CENTER not in ev3.buttons.pressed():
    wait(20)
try:
    motor.run_time(speed, 2000)
finally:
    motor.stop()
