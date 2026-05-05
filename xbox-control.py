from inputs import devices
from inputs import get_gamepad
import time

INTERVAL = 0.05

last_sent = time.time()

for device in devices:
    print(device)

# Controller input variables
x = 0
y = 0


def map_range(value, in_min, in_max, out_min, out_max):
    # Linear map to translate input value of range -32768, 32767 to 0, 180 output value
    # (value - in_min) / (in_max - in_min) is fraction inside the input range
    # (value - in_min) / (in_max - in_min) * (out_max - out_min) scales it to the output range, then + out_min
    return (value - in_min) / (in_max - in_min) * (out_max - out_min) + out_min


# Compute motor speeds left, right
def mix(x, y):
    # Calculate left and right turning speed values
    # y < 0 -> up
    # y > 0 -> down
    # x < 0 -> left
    # x > 0 -> right
    # if x < 0: left < right => turn left; if x > 0: right < left => turn right
    left_speed = y + x
    right_speed = y - x
    # Clip value for left and right using min and max functions
    left_speed = max(-32768, min(32767, left_speed))
    right_speed = max(-32768, min(32767, right_speed))
    left_speed = map_range(left_speed, -32768, 32767, 180, 0)  # max negative (forward) maps to 180 servo input, max positive (backwards) maps to 0 servo input
    right_speed = map_range(right_speed, -32768, 32767, 0, 180)  # max negative (forward) maps to 0 servo input, max positive (backwards) maps to 180 servo input
    return left_speed, right_speed


while True:
    events = get_gamepad()
    for event in events:  # Read x and y values from gamepad events
        if event.code == "ABS_X":
            x = event.state
        if event.code == "ABS_Y":
            y = event.state
        pass
    now = time.time()
    if now - last_sent >= INTERVAL:  # Conditional enforces a delay of 0.05s (INTERVAL value)
        last_sent = now
        left_speed, right_speed = mix(x, y)
        left_speed = int(round(left_speed))
        right_speed = int(round(right_speed))
        print(f"left: {left_speed} right: {right_speed}")
        time.sleep(0.001)
