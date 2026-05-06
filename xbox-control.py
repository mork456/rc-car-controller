from inputs import devices
from inputs import get_gamepad
import time
import serial
import sys
import threading

# argv[0] : script name
# argv[1] : first argument
if len(sys.argv) < 2:
    print("Usage: python xbox-control.py <port>")
    sys.exit(1)

port = sys.argv[1]

ser = serial.Serial(port, 9600)

for device in devices:
    print(device)

INTERVAL = 0.05

DEADZONE = 3000

# Controller input variables
x = 0
y = 0


def map_range(value, in_min, in_max, out_min, out_max):
    # Linear map to translate input value of range -32768, 32767 to 0, 180 output value
    # (value - in_min) / (in_max - in_min) is fraction inside the input range
    # (value - in_min) / (in_max - in_min) * (out_max - out_min) scales it to the output range, then + out_min
    return (value - in_min) / (in_max - in_min) * (out_max - out_min) + out_min


# Calculate left and right turning speed values
# y < 0 -> up
# y > 0 -> down
# x < 0 -> left
# x > 0 -> right
def mix(x, y):
    # Apply DEADZONE
    if abs(x) < DEADZONE:
        x = 0
    if abs(y) < DEADZONE:
        y = 0

    # if x < 0: left < right => turn left; if x > 0: right < left => turn right
    left_speed = y + x
    right_speed = y - x

    # Normalization
    max_val = max(abs(left_speed), abs(right_speed))
    if max_val > 32767:
        left_speed = left_speed / max_val * 32767
        right_speed = right_speed / max_val * 32767

    left_speed = map_range(left_speed, -32768, 32767, 180, 0)  # max negative (up) maps to 180 servo input, max positive (down) maps to 0 servo input
    right_speed = map_range(right_speed, -32768, 32767, 0, 180)  # max negative (up) maps to 0 servo input, max positive (down) maps to 180 servo input

    return left_speed, right_speed


def send_loop():
    while True:
        left_speed, right_speed = mix(-x, -y)  # Inverted parameters to function to correct opposite directions problem
        left_speed = int(round(left_speed))
        right_speed = int(round(right_speed))
        ser.write(f"{left_speed},{right_speed}\n".encode())  # Write to the serial port data encoded in bytes (binary)
        print(f"left: {left_speed} right: {right_speed}")
        time.sleep(INTERVAL)


# Run send_loop on a separate thread for performance
thread = threading.Thread(target=send_loop, daemon=True)
thread.start()


while True:
    events = get_gamepad()
    for event in events:  # Read x and y values from gamepad events
        if event.code == "ABS_X":
            x = event.state
        if event.code == "ABS_Y":
            y = event.state
