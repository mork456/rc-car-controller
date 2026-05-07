# RC Car Controller

Python script which computes the speed for the left and right servos using differential mixing from the controller input variables.

## Requirements

- Python 3.x
- Xbox controller (or compatible gamepad)
- [ble-serial](https://github.com/Jakeler/ble-serial) # Bridges HM-10 to a virtual serial port
- [com0com](https://sourceforge.net/projects/com0com) # create a virtual serial port pair (Windows only, must install signed version if secure boot is enabled)

## How to run

Create a Python venv and install dependencies:
```powershell/bash
python -m venv venv
.\venv\Scripts\activate # Windows
source venv/bin/activate # Unix
pip install pyserial inputs
pip install ble-serial
```

Create the virtual serial port pair using ```com0com``` on windows, or follow the procedure on your OS

Scan nearby BLE devices and connect to the HM-10
```powershell/bash
ble-scan # Note the MAC address of your device
ble-serial -d XX:XX:XX:XX:XX:XX -p COMx # Type the MAC address after -d and serial port name as COMx
```

Run the script, giving it as argument the twin serial port COMz
```powershell/bash
python xbox-control.py COMz
```

## How it Works

- The program uses multithreading to separate the sending loop to the reading inputs loop. This way, sending the last calculated speeds happens independently of if the speeds have changed, at an interval of 100ms. In a single loop implementation, ```get_gamepad()``` blocks until a new event arrives, meaning no commands would be sent while the stick is held still, triggering the firmware's 200ms stopping interval and stopping the robot.
- mix() applies differential mixing to the input ```x``` and ```y``` read from the input ```ABS_X``` and ```ABS_Y``` to calculate ```left_speed``` and ```right_speed```. Using the signs corresponding to their direction, it sets a speed differential which causes the robot to turn left or right based on input. It normalizes the calculated speeds while keeping their ratio, which provides better accuracy than clipping, and calls ```map_range()```, which uses a linear map to convert the processed speeds to the correct servo range. Since the servos are mounted mirrored, one motor's output range is inverted in so their driving direction is synchronized when given the same input. 
- The speeds are sent over serial in a format that the firmware expects, being ```"{left_speed},{right_speed}\n"```, which is encoded in bytes rather than a python string so it is interpretable. The firmware is designed to read until the ',' for the ```left_speed```, and from the ',' delimiting character to the end of the sent data for the ```right_speed```.

## Related Repo

The Arduino firmware which drives the robot from the data sent by this python script:

[rc-car-firmware](https://github.com/mork456/rc-car-firmware)
