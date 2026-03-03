# Hand Gesture Controlled Robot using Machine Learning and ESP32

![Project Status](https://img.shields.io/badge/Status-Complete-brightgreen)
![Python Version](https://img.shields.io/badge/Python-3.8+-blue)
![ESP32](https://img.shields.io/badge/ESP32-Arduino_Compatible-brightblue)
![License](https://img.shields.io/badge/License-MIT-brightgreen)

A beginner-friendly robotics project that combines **Computer Vision**, **Machine Learning**, and **Embedded Systems** to create a hand gesture-controlled robot.

## 🎯 Project Overview

This project demonstrates how to:
- Detect hand gestures using **MediaPipe** and **OpenCV**
- Recognize gestures and map them to control commands
- Communicate with an **ESP32** microcontroller via **Serial** or **WiFi**
- Control motors using an **L298N motor driver**
- Build a **2-wheel robot** that responds to your hand movements

## 🏗️ Architecture

```
Webcam → MediaPipe Hand Detection → Gesture Recognition → 
         Command Mapping → Serial/HTTP → ESP32 Microcontroller → 
         L298N Motor Driver → 2-Wheel Robot
```

## 🤖 Supported Gestures

| Gesture | Recognition | Command |
|---------|-------------|---------|
| Open Palm | All 5 fingers extended | **STOP** |
| Thumb Up | Only thumb extended, pointing up | **FORWARD** |
| Thumb Down | Only thumb extended, pointing down | **BACKWARD** |
| Index Left | Only index finger, pointing left | **LEFT** |
| Index Right | Only index finger, pointing right | **RIGHT** |

## 📂 Project Structure

```
gesture_robot/
│
├── computer_vision/
│   ├── gesture_detector.py      # Main gesture detection program
│   ├── send_command.py          # Serial/HTTP communication module
│   └── requirements.txt         # Python dependencies
│
├── esp32_code/
│   └── gesture_robot.ino        # ESP32 motor control firmware
│
├── docs/
│   └── circuit_diagram.md       # Hardware wiring guide
│
└── README.md                    # This file
```

## 🛠️ Hardware Components

### Essential
- **ESP32 Development Board** - Microcontroller
- **L298N Motor Driver Module** - Dual DC motor controller
- **2 × DC Motors** (3-6V) - For wheel movement
- **2 × Wheels** - Compatible with motor shafts
- **Robot Chassis** - Body structure (can be wooden or plastic)
- **Batteries/Power Supply** - 6-12V for motors, 5V for ESP32
- **Jumper Wires** - For connections
- **USB Cable** - For programming and serial communication
- **Webcam** - Any USB camera (built-in laptops work too)

### Optional
- **Ultrasonic Sensor (HC-SR04)** - Obstacle detection
- **Servo Motor** - For sensor rotation
- **Encoder Wheels** - For position feedback
- **Power Bank** - For portable ESP32 power

### Estimated Cost
- ESP32: $5-15
- L298N: $2-5
- Motors + Wheels: $10-20
- Chassis: $5-10
- Batteries/Power: $5-15
- Jumper Wires & Misc: $5-10
- **Total: ~$35-75** (excluding webcam which you likely have)

## 📋 Prerequisites

### Software Requirements
- **Python 3.8+** - For gesture detection
- **Arduino IDE** - For ESP32 programming
- **pip** - Python package manager
- **USB Drivers** - For ESP32 (CH340 or CP2102)

### Libraries to Install
```bash
pip install -r computer_vision/requirements.txt
```

## 🚀 Quick Start Guide

### Step 1: Set Up Python Environment

```bash
# Create virtual environment (optional but recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
cd computer_vision/
pip install -r requirements.txt
```

### Step 2: Upload Code to ESP32

1. **Install Arduino IDE**
   - Download from https://www.arduino.cc/en/software

2. **Install ESP32 Board**
   - In Arduino IDE: `File → Preferences`
   - Add to "Additional Boards Manager URLs":
     ```
     https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
     ```
   - Go to `Tools → Board → Boards Manager`
   - Search for "ESP32" and click Install

3. **Configure for ESP32**
   - `Tools → Board → "ESP32 Dev Module"`
   - `Tools → Port → COM3` (or your ESP32's COM port)
   - `Tools → Upload Speed → 115200`

4. **Upload Firmware**
   - Open `esp32_code/gesture_robot.ino` in Arduino IDE
   - Click Upload button (→)
   - Wait for "Upload Complete" message

### Step 3: Assemble Hardware

See [circuit_diagram.md](docs/circuit_diagram.md) for detailed wiring instructions:

**Quick Summary:**
- Connect ESP32 GPIO pins to L298N control pins
- Connect battery (6-12V) to L298N motor power pins
- Connect DC motors to L298N outputs
- Connect ESP32 GND to battery GND

### Step 4: Run Gesture Detection

```bash
cd computer_vision/
python gesture_detector.py
```

**Configuration** (edit gesture_detector.py):
- Change `port='COM3'` to your ESP32's COM port
- Adjust `baudrate=115200` if needed (ESP32 default is 115200)

### Step 5: Control Your Robot!

1. Position your hand in front of the webcam
2. Make gestures and watch the robot move:
   - **Open your palm** → Robot stops
   - **Thumb up** → Robot moves forward
   - **Thumb down** → Robot moves backward
   - **Point index left** → Robot turns left
   - **Point index right** → Robot turns right

## 💻 Code Walkthrough

### gesture_detector.py

**Main Functions:**
```python
class GestureDetector:
    detect_gesture(hand_landmarks)   # Identify gesture from hand
    draw_info(frame, gesture)         # Display info on video
    run()                             # Main loop
```

**Key Concepts:**
- Uses MediaPipe's hand pose estimation model
- Analyzes finger positions to identify gestures
- Sends commands to ESP32 via serial communication
- Shows real-time feedback on webcam feed

### send_command.py

**Communication Modes:**
```python
SerialCommunicator  # Send commands via USB serial
HTTPCommunicator    # Send commands via WiFi (optional)
```

**Usage:**
```python
from send_command import send_command_to_robot

send_command_to_robot('FORWARD', use_serial=True, port='COM3')
```

### gesture_robot.ino

**Motor Control Functions:**
```cpp
void moveForward()    // Both motors forward
void moveBackward()   // Both motors backward
void turnLeft()       // Right faster, left slower
void turnRight()      // Left faster, right slower
void stopRobot()      // All motors off
```

**Command Processing:**
```cpp
void handleSerialInput()   // Read commands from Python
void executeCommand()      // Execute movement command
```

## 🔧 Configuration Options

### Camera Settings (gesture_detector.py)
```python
camera_index = 0          # 0 for default, 1 for external camera
```

### Communication Settings
```python
# Serial (recommended for beginners)
use_serial = True
port = 'COM3'             # Change to your ESP32 port
baudrate = 115200         # Standard for ESP32

# WiFi (optional)
use_serial = False
esp32_ip = '192.168.1.100'
esp32_port = 80
```

### Motor Speed (gesture_robot.ino)
```cpp
#define MOTOR_SPEED 200   // 0-255 (increase for more speed)
```

### Detection Sensitivity
```python
min_detection_confidence = 0.7   # Hand detection threshold
min_tracking_confidence = 0.5    # Tracking quality threshold
```

## 🐛 Troubleshooting

### Camera Not Working
```
Problem: "Failed to capture frame"
Solution: 
  - Check webcam is connected
  - Try another camera (camera_index=1)
  - Check permissions (Windows/Mac sometimes blocks cameras)
```

### No Gesture Detected
```
Problem: Gestures not recognized despite good hand visibility
Solution:
  - Ensure good lighting
  - Keep hand at ~30-50cm from camera
  - Make gestures slowly and clearly
  - Adjust min_detection_confidence in code
```

### Serial Connection Failed
```
Problem: "Failed to connect to COM3"
Solution:
  - Check ESP32 is connected via USB
  - Verify correct COM port (check Device Manager)
  - Install CH340/CP2102 USB drivers
  - Try different USB cable
  - Restart Python program
```

### Motors Not Moving
```
Problem: Commands sent but robot doesn't move
Solution:
  - Verify battery is charged
  - Check motor connections to L298N
  - Confirm wiring matches circuit_diagram.md
  - Test motors with multimeter
  - Adjust MOTOR_SPEED value higher
```

### Robot Moves in Circles
```
Problem: Robot circles instead of going straight
Solution:
  - One motor is faster than the other
  - Adjust motor PWM values in ESP32 code
  - Check wheel sizes are equal
  - Verify motor connections are correct
```

## 📚 Theory Behind the Project

### 1. Hand Detection (MediaPipe)
- Uses TensorFlow Lite for real-time hand tracking
- Outputs 21 3D landmarks (hand joints)
- Works in ~6ms on modern computers

### 2. Gesture Recognition
- Analyzes relative finger positions
- Compares distances between landmarks
- Implements simple logic trees for classification

### 3. Serial Communication
- USB serial at 115200 baud
- Commands sent as text strings with newline terminator
- ESP32 responds with confirmation messages

### 4. Motor Control (PWM)
- ESP32 uses PWM (Pulse Width Modulation) for speed
- L298N motor driver amplifies signal for motors
- Frequency: 5 kHz, Resolution: 8-bit (0-255)

## 🎓 Learning Outcomes

By completing this project, you'll understand:
- ✅ Computer Vision and hand pose estimation
- ✅ Real-time gesture recognition
- ✅ Serial communication protocols
- ✅ Microcontroller programming (ESP32)
- ✅ Motor control with PWM
- ✅ System integration (combining multiple technologies)

## 🔄 Workflow Diagram

```
START
  ↓
Capture Frame from Webcam
  ↓
Convert to RGB for MediaPipe
  ↓
Detect Hand Landmarks
  ↓
Analyze Finger Positions
  ↓
Classify Gesture (Palm/Thumb/Index)
  ↓
Smooth using History Buffer
  ↓
Map to Command (FORWARD/STOP/etc)
  ↓
Send via Serial to ESP32
  ↓
ESP32 Receives and Parses
  ↓
Control Motor Driver Pins
  ↓
Motors Spin, Robot Moves
  ↓
Display Feedback on Screen
  ↓
LOOP until 'q' pressed
  ↓
Cleanup and Exit
```

## 🎯 Advanced Features (Optional)

### 1. Custom ML Model Training
```python
# Collect gesture data
# Train TensorFlow model
# Replace MediaPipe with your model
```

### 2. Web Dashboard
```python
# Use Flask to create web interface
# View camera feed from browser
# Send commands via web buttons
```

### 3. Hybrid Control
```
Combine:
- Voice commands (speech recognition)
- Gesture control
- Mobile app control
```

### 4. Obstacle Avoidance
```python
# Add HC-SR04 ultrasonic sensor
# Detect obstacles
# Autonomously navigate around them
```

### 5. Path Planning
```
- Store command sequences
- Record and playback paths
- Create autonomous routines
```

## 📊 Performance Metrics

| Metric | Value | Notes |
|--------|-------|-------|
| Detection FPS | 20-30 | Depends on CPU |
| Detection Latency | 30-50ms | Time to recognize gesture |
| Serial Latency | ~10ms | Time for command to reach ESP32 |
| Motor Response | ~100ms | Time for motor to start moving |
| **Total End-to-End Latency** | **~150-200ms** | Acceptable for real-time control |

## 🚀 Deployment Options

### Option 1: Laptop (Development)
- USB power for ESP32
- USB camera for gesture detection
- Best for learning and debugging

### Option 2: Raspberry Pi (Portable)
- Replace ESP32 with Raspberry Pi (if desired)
- Use Raspberry Pi camera
- Single power source for entire system

### Option 3: ESP32 with Local ML
- Run gesture detection on ESP32 itself
- Eliminate need for PC/laptop
- Requires stronger ESP32 variant (S3/S4)

## 📖 Project References

### Computer Vision
- [OpenCV Documentation](https://docs.opencv.org/)
- [MediaPipe Solutions](https://developers.google.com/mediapipe)
- [Hand Tracking with MediaPipe](https://google.github.io/mediapipe/solutions/hands)

### Embedded Systems
- [ESP32 Documentation](https://docs.espressif.com/projects/esp32-devkitc/)
- [Arduino IDE for ESP32](https://github.com/espressif/arduino-esp32)
- [L298N Motor Driver](https://datasheets.maximintegrated.com/en/ds/L298.pdf)

### Robotics Concepts
- [Introduction to Robotics](https://mitpress.mit.edu/9780262033275/introduction-to-robotics/)
- [DC Motor Control](https://learn.sparkfun.com/tutorials/hobby-servo-tutorial)

## 🤝 Contributing

Have improvements? Here's how to contribute:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/YourFeature`)
3. Commit changes (`git commit -m 'Add YourFeature'`)
4. Push to branch (`git push origin feature/YourFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the **MIT License** - see LICENSE file for details.

## ⚠️ Safety & Disclaimer

- **Electrical Safety**: Handle high-voltage components carefully
- **Moving Parts**: Keep fingers away from rotating motors
- **Battery Safety**: Never short-circuit batteries
- **Use Responsibly**: This is an educational project
- **No Warranty**: Use at your own risk

## 🙋 FAQ

**Q: Can I use a different motor driver?**
A: Yes! Modify the GPIO pins in gesture_robot.ino to match your driver.

**Q: What if my camera is very slow?**
A: Lower the detection confidence threshold or use a better camera.

**Q: Can I control multiple robots?**
A: Yes! Modify code to send commands to multiple ESP32 devices.

**Q: How far can the WiFi control reach?**
A: Depends on your router, typically 20-50 meters.

**Q: Can I use this with ROS (Robot Operating System)?**
A: Yes! Create ROS nodes for gesture detection and motor control.

## 📧 Support

Having trouble? 
- Check the troubleshooting section
- Review the circuit diagram
- Post in robotics forums (r/robotics, Arduino forums)
- Check ESP32 and MediaPipe documentation

## 🎓 Educational Value

This project integrates:
- **Computer Science**: ML, image processing, algorithms
- **Electronics**: Circuits, power management, motor control
- **Mechanical Engineering**: Chassis design, wheel mechanics
- **Signal Processing**: Real-time data processing
- **Communication**: Serial protocols, data transmission

Perfect for:
- High school STEM projects
- University embedded systems courses
- Robotics competitions
- Self-learning and experimentation

---

**Happy Gesturing! 🤖👋**

Last Updated: March 2026
