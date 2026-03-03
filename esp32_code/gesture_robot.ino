/*
  Hand Gesture Controlled Robot - ESP32 Code
  
  Controls a 2-wheel robot via L298N motor driver
  Receives commands from Python via Serial (USB) or WiFi
  
  Commands: FORWARD, BACKWARD, LEFT, RIGHT, STOP
  
  Pin Configuration:
  Motor 1 (Left):
    - IN1: GPIO 26 (Forward)
    - IN2: GPIO 27 (Backward)
    - ENa: GPIO 12 (PWM, Speed control)
  
  Motor 2 (Right):
    - IN3: GPIO 14 (Forward)
    - IN4: GPIO 13 (Backward)
    - ENb: GPIO 25 (PWM, Speed control)
*/

#include <WiFi.h>
#include <ESPAsyncWebServer.h>

// ==================== MOTOR PIN DEFINITIONS ====================
// Left Motor (Motor A)
#define IN1_PIN    26  // Forward
#define IN2_PIN    27  // Backward
#define ENA_PIN    12  // PWM Speed control (0-255)

// Right Motor (Motor B)
#define IN3_PIN    14  // Forward
#define IN4_PIN    13  // Backward
#define ENB_PIN    25  // PWM Speed control (0-255)

// PWM Configuration
#define PWM_FREQUENCY  5000  // 5 kHz
#define PWM_RESOLUTION 8     // 8-bit (0-255)
#define ENA_CHANNEL    0
#define ENB_CHANNEL    1

// Motor Speed (0-255)
#define MOTOR_SPEED    200   // Adjust this for faster/slower movement

// ==================== WIFI CONFIGURATION (OPTIONAL) ====================
const char* ssid = "Your_SSID";        // WiFi network name
const char* password = "Your_Password"; // WiFi password
bool USE_WIFI = false;                 // Set to true to enable WiFi mode

// Create async web server for HTTP commands
AsyncWebServer server(80);

// ==================== SERIAL CONFIGURATION ====================
const int BAUD_RATE = 115200;
const int SERIAL_TIMEOUT = 100;  // ms
String inputBuffer = "";
bool USE_SERIAL = true;          // Always active for debugging

// ==================== FUNCTION PROTOTYPES ====================
void setupMotorPins();
void setupPWM();
void setupSerial();
void setupWiFi();
void setupWebServer();
void setMotorSpeed(int motor, int speed);
void moveForward();
void moveBackward();
void turnLeft();
void turnRight();
void stopRobot();
void executeCommand(String command);
void handleSerialInput();
void debugPrint(String message);

// ==================== SETUP ====================
void setup() {
  // Initialize serial for debugging
  setupSerial();
  
  debugPrint("========================================");
  debugPrint("Hand Gesture Robot - ESP32 Initialization");
  debugPrint("========================================");
  
  // Setup motor pins and PWM
  setupMotorPins();
  setupPWM();
  debugPrint("[OK] Motor pins configured");
  
  // Stop robot initially
  stopRobot();
  debugPrint("[OK] Robot in STOP state");
  
  // Optional: Setup WiFi and web server
  if (USE_WIFI) {
    setupWiFi();
    setupWebServer();
    debugPrint("[OK] WiFi and Web Server ready");
  } else {
    debugPrint("[INFO] WiFi disabled - Using Serial only");
  }
  
  debugPrint("[READY] Waiting for commands...\n");
}

// ==================== MAIN LOOP ====================
void loop() {
  // Handle serial input
  if (USE_SERIAL) {
    handleSerialInput();
  }
  
  // Small delay to prevent overwhelming the processor
  delay(10);
}

// ==================== MOTOR CONTROL FUNCTIONS ====================

void setupMotorPins() {
  /*
    Configure motor control pins as outputs
  */
  pinMode(IN1_PIN, OUTPUT);
  pinMode(IN2_PIN, OUTPUT);
  pinMode(ENA_PIN, OUTPUT);
  
  pinMode(IN3_PIN, OUTPUT);
  pinMode(IN4_PIN, OUTPUT);
  pinMode(ENB_PIN, OUTPUT);
  
  // Set all pins to LOW initially
  digitalWrite(IN1_PIN, LOW);
  digitalWrite(IN2_PIN, LOW);
  digitalWrite(IN3_PIN, LOW);
  digitalWrite(IN4_PIN, LOW);
}

void setupPWM() {
  /*
    Setup PWM for motor speed control
    Using LEDC (PWM) peripheral of ESP32
  */
  // Configure PWM for ENA (Motor A speed)
  ledcSetup(ENA_CHANNEL, PWM_FREQUENCY, PWM_RESOLUTION);
  ledcAttachPin(ENA_PIN, ENA_CHANNEL);
  ledcWrite(ENA_CHANNEL, 0);
  
  // Configure PWM for ENB (Motor B speed)
  ledcSetup(ENB_CHANNEL, PWM_FREQUENCY, PWM_RESOLUTION);
  ledcAttachPin(ENB_PIN, ENB_CHANNEL);
  ledcWrite(ENB_CHANNEL, 0);
}

void setMotorSpeed(int motor, int speed) {
  /*
    Set motor speed via PWM
    motor: 1 (left/A) or 2 (right/B)
    speed: 0-255 (0 = stop, 255 = full speed)
  */
  speed = constrain(speed, 0, 255);
  
  if (motor == 1) {
    ledcWrite(ENA_CHANNEL, speed);
  } else if (motor == 2) {
    ledcWrite(ENB_CHANNEL, speed);
  }
}

void moveForward() {
  /*
    Move robot forward
    Both motors rotate forward
  */
  debugPrint("[FORWARD] Moving forward");
  
  // Left motor forward
  digitalWrite(IN1_PIN, HIGH);
  digitalWrite(IN2_PIN, LOW);
  setMotorSpeed(1, MOTOR_SPEED);
  
  // Right motor forward
  digitalWrite(IN3_PIN, HIGH);
  digitalWrite(IN4_PIN, LOW);
  setMotorSpeed(2, MOTOR_SPEED);
}

void moveBackward() {
  /*
    Move robot backward
    Both motors rotate backward
  */
  debugPrint("[BACKWARD] Moving backward");
  
  // Left motor backward
  digitalWrite(IN1_PIN, LOW);
  digitalWrite(IN2_PIN, HIGH);
  setMotorSpeed(1, MOTOR_SPEED);
  
  // Right motor backward
  digitalWrite(IN3_PIN, LOW);
  digitalWrite(IN4_PIN, HIGH);
  setMotorSpeed(2, MOTOR_SPEED);
}

void turnLeft() {
  /*
    Turn robot left
    Left motor slower/stopped, right motor forward
  */
  debugPrint("[LEFT] Turning left");
  
  // Left motor slower
  digitalWrite(IN1_PIN, HIGH);
  digitalWrite(IN2_PIN, LOW);
  setMotorSpeed(1, MOTOR_SPEED / 2);  // Half speed
  
  // Right motor full speed
  digitalWrite(IN3_PIN, HIGH);
  digitalWrite(IN4_PIN, LOW);
  setMotorSpeed(2, MOTOR_SPEED);
}

void turnRight() {
  /*
    Turn robot right
    Right motor slower/stopped, left motor forward
  */
  debugPrint("[RIGHT] Turning right");
  
  // Left motor full speed
  digitalWrite(IN1_PIN, HIGH);
  digitalWrite(IN2_PIN, LOW);
  setMotorSpeed(1, MOTOR_SPEED);
  
  // Right motor slower
  digitalWrite(IN3_PIN, HIGH);
  digitalWrite(IN4_PIN, LOW);
  setMotorSpeed(2, MOTOR_SPEED / 2);  // Half speed
}

void stopRobot() {
  /*
    Stop the robot
    Disable all motors
  */
  debugPrint("[STOP] Robot stopped");
  
  // Cut power to all motors
  setMotorSpeed(1, 0);
  setMotorSpeed(2, 0);
  
  // Set direction pins (doesn't matter when speed is 0)
  digitalWrite(IN1_PIN, LOW);
  digitalWrite(IN2_PIN, LOW);
  digitalWrite(IN3_PIN, LOW);
  digitalWrite(IN4_PIN, LOW);
}

// ==================== COMMAND EXECUTION ====================

void executeCommand(String command) {
  /*
    Execute robot movement command
    Supported commands: FORWARD, BACKWARD, LEFT, RIGHT, STOP
  */
  command.toUpperCase();  // Convert to uppercase
  command.trim();         // Remove trailing whitespace
  
  if (command == "FORWARD") {
    moveForward();
  }
  else if (command == "BACKWARD") {
    moveBackward();
  }
  else if (command == "LEFT") {
    turnLeft();
  }
  else if (command == "RIGHT") {
    turnRight();
  }
  else if (command == "STOP") {
    stopRobot();
  }
  else {
    debugPrint("[ERROR] Unknown command: " + command);
    debugPrint("[INFO] Valid commands: FORWARD, BACKWARD, LEFT, RIGHT, STOP");
  }
}

// ==================== SERIAL COMMUNICATION ====================

void setupSerial() {
  /*
    Initialize Serial communication for debug and command input
  */
  Serial.begin(BAUD_RATE);
  
  // Wait for serial port to be ready
  while (!Serial && millis() < 5000) {
    delay(100);
  }
  
  delay(500);
}

void handleSerialInput() {
  /*
    Read and process commands from serial input
    Commands should end with newline character
  */
  while (Serial.available() > 0) {
    char inChar = Serial.read();
    
    if (inChar == '\n' || inChar == '\r') {
      // Command complete
      if (inputBuffer.length() > 0) {
        debugPrint("[RX] Received: " + inputBuffer);
        executeCommand(inputBuffer);
        inputBuffer = "";  // Clear buffer
      }
    }
    else {
      // Add character to buffer
      inputBuffer += inChar;
    }
  }
}

void debugPrint(String message) {
  /*
    Print debug message with timestamp
  */
  unsigned long timeMs = millis();
  Serial.print("[");
  Serial.print(timeMs);
  Serial.print("ms] ");
  Serial.println(message);
}

// ==================== WIFI SETUP (OPTIONAL) ====================

void setupWiFi() {
  /*
    Connect to WiFi network
  */
  debugPrint("[WiFi] Connecting to: " + String(ssid));
  
  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  Serial.println();
  
  if (WiFi.status() == WL_CONNECTED) {
    debugPrint("[WiFi] Connected!");
    debugPrint("[WiFi] IP Address: " + WiFi.localIP().toString());
  } else {
    debugPrint("[WiFi] Connection failed!");
    USE_WIFI = false;
  }
}

void setupWebServer() {
  /*
    Setup HTTP web server for command reception
    Endpoints:
      GET /status        - Returns robot status
      GET /command/<cmd> - Execute command
  */
  
  // Status endpoint
  server.on("/status", HTTP_GET, [](AsyncWebServerRequest * request) {
    request->send(200, "text/plain", "ESP32 Robot Ready");
  });
  
  // Command endpoint
  server.on("/command/:cmd", HTTP_GET, [](AsyncWebServerRequest * request) {
    if (request->hasParam("cmd")) {
      String command = request->getParam("cmd")->value();
      debugPrint("[HTTP] Command received: " + command);
      executeCommand(command);
      request->send(200, "text/plain", "OK");
    } else {
      request->send(400, "text/plain", "Missing command parameter");
    }
  });
  
  // Start server
  server.begin();
  debugPrint("[Web] HTTP server started on port 80");
}

/*
  ==================== QUICK REFERENCE ====================
  
  COMMANDS TO SEND:
  Serial (via USB):
    - Open Arduino Serial Monitor at 115200 baud
    - Type: FORWARD (press Enter)
    - Observe robot movement
  
  WiFi (via HTTP):
    - GET http://192.168.x.x/command/FORWARD
    - GET http://192.168.x.x/command/LEFT
    - GET http://192.168.x.x/status
  
  MOTOR TROUBLESHOOTING:
  1. Robot doesn't move:
     - Check motor connections to L298N
     - Verify motor power supply
     - Check PWM frequency not too high
  
  2. Robot moves in circles:
     - Adjust MOTOR_SPEED for individual motors
     - Check if motors have same power
  
  3. Motor driver gets hot:
     - Check for short circuits
     - Lower MOTOR_SPEED value
     - Check motor current rating
  
  ==================== PINOUT SUMMARY ====================
  
  ESP32 Pin -> L298N Function -> Motor
  
  GPIO26   -> IN1     -> Motor A Forward
  GPIO27   -> IN2     -> Motor A Backward
  GPIO12   -> ENa     -> Motor A Speed (PWM)
  
  GPIO14   -> IN3     -> Motor B Forward
  GPIO13   -> IN4     -> Motor B Backward
  GPIO25   -> ENb     -> Motor B Speed (PWM)
  
  GND      -> GND     -> Common Ground
  5V/Vin   -> +5V     -> Power Supply (5V)
  
  Motor    -> OUT1,2  -> Motor A (Left)
  Motor    -> OUT3,4  -> Motor B (Right)
  Power    -> 12V     -> Motor Power Supply
*/
