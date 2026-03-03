# Circuit Diagram and Hardware Connections

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    HAND GESTURE ROBOT SYSTEM                    │
└─────────────────────────────────────────────────────────────────┘

    Webcam              Python Script              ESP32            Motors
      │                     │                        │                │
      ├──► Gesture ─────► Command ─────► Serial ──► Microcontroller ──► Movement
      │    Detector        Sender       (USB)      & Logic
      └─────────────────────────────────────────────────────────────┘
                            Feedback
```

## Component List

### Essential Components
1. **ESP32 Development Board** - Microcontroller (any ESP32 variant)
   - USB-C or Micro-USB connector for serial communication
   
2. **L298N Motor Driver Module**
   - Dual DC motor driver
   - Max 35V, 25A per channel
   - 5 logic pins + power pins

3. **2x DC Motors** (3-12V recommended for robots)
   - TT Motor (3-6V, popular for hobby robots)
   - or similar small DC motors
   - Typical specs: 3-6V, 0.2-1A each

4. **2x Wheels** - Compatible with motor shafts

5. **Robot Chassis** - Suitable for 2-wheel configuration

6. **Power Supply**
   - For ESP32: 5V USB power (gets power from computer via serial)
   - For Motors: 6-12V (4-8 AA batteries, or rechargeable battery pack)
   - Can use same power supply if 5V with adequate amperage

7. **Jumper Wires** - Both male and female connectors

8. **USB Cable** - For ESP32 programming and serial communication

### Optional Components
- Motor encoder discs (for speed feedback)
- Ultrasonic sensor (HC-SR04) for obstacle detection
- Servo motor for sensor control
- Li-Po battery (3.7V x2 for 7.4V system)
- Power bank (for ESP32 portability)

---

## Detailed Wiring Diagram

### L298N Motor Driver Pinout

```
         L298N Module
    ┌──────────────────┐
    │   IN1  IN2  IN3  │
    │    │    │    │   │
    │    ↓    ↓    ↓   │ (Control pins to ESP32)
    │                  │
    │   IN4  GND  +5V  │
    │    │    │    │   │
    │    ↓    ↓    ↓   │ (Power pins)
    │                  │
    │  OUT1 OUT2 OUT3  │
    │    │    │    │   │
    │    ↓    ↓    ↓   │ (Motor outputs)
    │                  │
    │  OUT4 +12V GND   │
    │    │    │    │   │
    │    ↓    ↓    ↓   │ (Motor power)
    └──────────────────┘
```

### Complete Wiring Table

#### Control Pins (ESP32 to L298N)
| ESP32 GPIO | L298N Pin | Function | Motor | Direction |
|-----------|-----------|----------|-------|-----------|
| GPIO 26   | IN1       | Motor A Forward  | Left  | Forward |
| GPIO 27   | IN2       | Motor A Backward | Left  | Backward |
| GPIO 14   | IN3       | Motor B Forward  | Right | Forward |
| GPIO 13   | IN4       | Motor B Backward | Right | Backward |
| GPIO 12   | ENa       | Motor A Speed    | Left  | PWM (0-255) |
| GPIO 25   | ENb       | Motor B Speed    | Right | PWM (0-255) |
| GND       | GND       | Common Ground    | -     | Return |

#### Power Connections
| Source    | L298N      | Voltage | Current |
|-----------|-----------|---------|---------|
| USB Power | +5V       | 5V      | ~500mA  |
| Battery   | +12V      | 6-12V   | 1-2A    |
| Battery/USB| GND/GND  | 0V      | Common  |

#### Motor Connections
| Motor     | L298N Output | Notes |
|-----------|-------------|-------|
| Motor A (Left)  | OUT1 & OUT2 | Rotation direction depends on polarity |
| Motor B (Right) | OUT3 & OUT4 | Rotation direction depends on polarity |

---

## ASCII Circuit Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                                                                     │
│  ESP32 DEVELOPMENT BOARD                                            │
│  ┌───────────────────────┐                                          │
│  │                       │                                          │
│  │  GPIO26 ──────────────┼──────► IN1                               │
│  │  GPIO27 ──────────────┼──────► IN2                               │
│  │  GPIO14 ──────────────┼──────► IN3                               │
│  │  GPIO13 ──────────────┼──────► IN4                               │
│  │  GPIO12 ──────────────┼──────► ENa                               │
│  │  GPIO25 ──────────────┼──────► ENb                               │
│  │  GND    ──────────────┼──────► GND        ┌──────────────────┐   │
│  │  5V ─────────────────────────────────────►│ L298N MOTOR      │   │
│  │                       │                   │ DRIVER MODULE    │   │
│  └───────────────────────┘                   │                  │   │
│                                              │ +5V ────────────►│   │
│  USB Connection                              │ GND ────────────►│   │
│  ┌─────────────┐                             │                  │   │
│  │  USB Port   │                             │ +12V ───────────►│   │
│  │  (Power &   │                             │ GND ────────────►│   │
│  │   Serial)   │                             │                  │   │
│  └─────────────┘                             │ OUT1 ──┐         │   │
│         │                                    │ OUT2 ──┤        │   │
│         └────► 5V Power to GPIO              │ OUT3 ──┤  LEFT  │   │
│                                              │ OUT4 ──┘ MOTOR  │   │
│                                              │                  │   │
│                                              │ OUT1 ──┐         │   │
│  Battery Pack (6-12V)                        │ OUT2 ──┤        │   │
│  ┌─────────────┐                             │ OUT3 ──┤ RIGHT  │   │
│  │ + ─ + ─ + ─ │                             │ OUT4 ──┘ MOTOR  │   │
│  │ 6-12V Supply│                             │                  │   │
│  └─────────────┘                             └──────────────────┘   │
│         │                                                           │
│         └────► 12V + GND to L298N                                  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Step-by-Step Wiring Instructions

### Part 1: Prepare ESP32
1. Connect ESP32 to computer via USB cable
2. Install USB drivers (CH340 or CP2102) if needed
3. Note the COM port (COM3, COM4, etc.)

### Part 2: Connect Control Pins (ESP32 to L298N)
Use **male-to-female jumper wires**:

```
ESP32 GPIO Pin  →  L298N Input Pin
─────────────────────────────────
26              →  IN1
27              →  IN2
14              →  IN3
13              →  IN4
12              →  ENa
25              →  ENb
GND             →  GND
```

### Part 3: Connect Power (Battery to L298N)
Use **thicker wires** for power connections:

```
Battery Red (+12V)  →  L298N +12V input
Battery Black (GND) →  L298N GND input
```

### Part 4: Connect Motors
```
Left Motor Leads    → L298N OUT1 & OUT2
Right Motor Leads   → L298N OUT3 & OUT4

Note: If motor spins backward, reverse the wires.
```

### Part 5: Connect Power Supply Ground
**Important**: Connect battery GND to ESP32 GND:
```
Battery GND  →  L298N GND  →  ESP32 GND
```

This ensures all devices share the same reference potential.

---

## Motor Direction Control Logic

### Truth Table for Motor Control

#### Motor A (Left Motor)
| IN1 | IN2 | ENa | Action |
|-----|-----|-----|--------|
|  0  |  0  |  0  | Stop   |
|  0  |  0  |  X  | Stop   |
|  1  |  0  |  X  | Forward |
|  0  |  1  |  X  | Backward |
|  1  |  1  |  X  | Brake  |

(Same for Motor B with IN3/IN4 pins)

### Example: Move Forward
```
Left Motor:   IN1=HIGH, IN2=LOW,  ENa=200
Right Motor:  IN3=HIGH, IN4=LOW,  ENb=200
```

### Example: Turn Left (rotate counter-clockwise)
```
Left Motor:   IN1=HIGH, IN2=LOW,  ENa=100  (slower)
Right Motor:  IN3=HIGH, IN4=LOW,  ENb=200  (faster)
```

---

## Voltage Level Reference

| Component | Operating Voltage | Logic Voltage |
|-----------|------------------|---------------|
| ESP32     | 3.3V (logic)     | 3.3V GPIO    |
| L298N     | 5V (logic), 35V (motor) | 5V input |
| DC Motor  | 3-12V typical    | N/A          |
| USB Power | 5V               | -            |

**Note**: L298N IN pins accept 5V but ESP32 outputs 3.3V. This is fine because:
- 3.3V > 2.5V (L298N logic threshold), so GPIO reads as HIGH
- Some people add 5V level shifters for reliability

---

## Power Supply Calculations

### Current Draw Estimation
```
ESP32:              ~100-200 mA (with WiFi)
L298N Module:       ~50-100 mA (logic)
Each DC Motor:      ~200-500 mA (depends on load)

Total estimated:    ~500-1200 mA
```

### Power Supply Recommendations
- **USB power** (500 mA): Sufficient for ESP32 only
- **6V 4-battery pack** (1000+ mAh): Good for small robots
- **9V battery**: Adequate for testing
- **Li-Po 2S (7.4V)** 1500+ mAh: Good for extended use
- **12V lead-acid**: For heavy-duty robots

---

## Troubleshooting Checklist

### Motors don't turn
- [ ] Check battery voltage (use multimeter)
- [ ] Verify motor polarity (reversed = reverse rotation)
- [ ] Confirm wiring: ESP32 GND → L298N GND → Battery GND
- [ ] Test pins with multimeter in diode mode
- [ ] Try lower speed value first

### Robot moves only in circles
- [ ] Motors have different speeds: adjust ENa/ENb values
- [ ] Motor shaft might be misaligned
- [ ] Wheels different sizes: verify same diameter

### serial communication issues
- [ ] Check COM port in Device Manager
- [ ] Verify baud rate: 115200 bps
- [ ] Try different USB cable
- [ ] Install CH340/CP2102 drivers

### ESP32 not responding
- [ ] Check USB power LED on board
- [ ] Verify Arduino IDE shows correct board: "ESP32 Dev Module"
- [ ] Make sure code uploaded successfully
- [ ] Press RESET button on ESP32

---

## Safety Notes

⚠️ **Important Safety Warnings**

1. **Electrical Safety**
   - Never touch motor terminals while powered
   - Keep fingers away from rotating wheels
   - Use insulated tools for connections

2. **Battery Safety**
   - Don't short battery terminals
   - Avoid over-discharging Li-Po batteries
   - Charge batteries in safe location
   - Use proper charger for battery type

3. **Component Protection**
   - Don't exceed voltage ratings
   - Add protective resistors to GPIO if using 5V logic devices
   - Ensure proper grounding

---

## Optional: Advanced Configurations

### Configuration 1: With Obstacle Detection
```
HC-SR04 Ultrasonic Sensor
├─ TRIG → GPIO 32
├─ ECHO → GPIO 35
├─ VCC  → 5V
└─ GND  → GND
```

### Configuration 2: With Servo Control
```
Servo Motor
├─ Signal → GPIO 4
├─ VCC    → 5V
└─ GND    → GND
```

### Configuration 3: With Battery Monitoring
```
Analog Input (Battery Voltage Divider)
├─ Output → GPIO 34 (ADC input)
├─ From Battery +12V (through voltage divider)
└─ To GND
```

---

## References

- **ESP32 Pinout**: [Espressif ESP32 Documentation](https://www.espressif.com/en/products/socs/esp32)
- **L298N Datasheet**: [L298N Motor Driver](https://www.alldatasheet.com/datasheet-pdf/pdf/63396/ST/L298N.html)
- **Arduino IDE Setup**: [Arduino IDE ESP32 Boards Manager](https://github.com/espressif/arduino-esp32)

