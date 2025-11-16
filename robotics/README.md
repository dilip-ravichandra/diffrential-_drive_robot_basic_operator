# Differential Drive Robot Basic Operator

A pygame-based robotics simulation for controlling a differential drive robot using keyboard input.

## Features

- Real-time robot simulation using pygame
- Keyboard-controlled movement and rotation
- Physics-based position and orientation updates
- Visual display of robot state on a 2D map

## Requirements

- Python 3.10+
- pygame
- numpy

## Installation

1. Clone the repository:
```bash
git clone https://github.com/dilip-ravichandra/differential_drive_robot_basic_operator.git
cd differential_drive_robot_basic_operator
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux
```

3. Install dependencies:
```bash
pip install pygame numpy
```

## Usage

Run the simulation:
```bash
python model.py
```

### Controls

- **UP Arrow**: Move forward
- **DOWN Arrow**: Move backward
- **LEFT Arrow**: Rotate counter-clockwise
- **RIGHT Arrow**: Rotate clockwise
- **Close Window**: Stop simulation

## Project Structure

- `model.py` - Main simulation script with robot and environment classes
- `diagram.html` - HTML visualization/documentation (optional)

## Notes

- The robot requires an image file (`diffdrive.png`) to display. Update the path in `model.py` line 59 if needed.
- The simulation runs at variable frame rates based on system performance.

## Author

Dilip Ravichandra

## License

MIT
