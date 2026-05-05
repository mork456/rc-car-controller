from inputs import devices
from inputs import get_gamepad
import time

INTERVAL = 0.05

last_sent = time.time()

for device in devices:
    print(device)

x = 0
y = 0

x_min, x_max = 0, 0
y_min, y_max = 0, 0


def get_commands(x, y):
    if abs(x) < 5000 and abs(y) < 5000:
        return ' '
    if abs(y) >= abs(x):
        return 'w' if y < 0 else 's'
    else:
        return 'a' if x < 0 else 'd'


while True:
    events = get_gamepad()
    for event in events:
        if event.code == "ABS_X":
            x = event.state
        if event.code == "ABS_Y":
            y = event.state
        pass
    now = time.time()
    if now - last_sent >= INTERVAL:
        last_sent = now
        print(get_commands(x, y))
        x_min = min(x_min, x)
        x_max = max(x_max, x)
        y_min = min(y_min, y)
        y_max = max(y_max, y)
        print(f"X: {x_min} to {x_max} | Y: {y_min} to {y_max}")
        x = 0
        y = 0
