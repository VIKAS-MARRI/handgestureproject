"""
Hand Gesture Detector using MediaPipe
Detects hand gestures and maps them to robot control commands.
Gestures: Open Palm (STOP), Thumb Up (FORWARD), Thumb Down (BACKWARD),
         Index Left (LEFT), Index Right (RIGHT)
"""

import cv2
import mediapipe as mp
import numpy as np
from collections import deque
import time
from send_command import send_command_to_robot

# Initialize MediaPipe Hand Detection
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

# Gesture history for smoothing (to avoid frequent gesture changes)
gesture_history = deque(maxlen=5)
GESTURE_THRESHOLD = 3  # Require consistent gesture for 3 frames

# Gesture mappings
GESTURE_COMMANDS = {
    'OPEN_PALM': 'STOP',
    'THUMB_UP': 'FORWARD',
    'THUMB_DOWN': 'BACKWARD',
    'INDEX_LEFT': 'LEFT',
    'INDEX_RIGHT': 'RIGHT'
}

# Color codes for display
COLORS = {
    'GREEN': (0, 255, 0),
    'RED': (0, 0, 255),
    'BLUE': (255, 0, 0),
    'YELLOW': (0, 255, 255),
    'WHITE': (255, 255, 255)
}


class GestureDetector:
    """
    Detects hand gestures from webcam feed using MediaPipe.
    """
    
    def __init__(self, camera_index=0, use_serial=True, port='COM3', baudrate=115200):
        """
        Initialize gesture detector.
        
        Args:
            camera_index: Webcam index (usually 0 for default camera)
            use_serial: If True, send commands via Serial; if False, via HTTP
            port: Serial port (e.g., 'COM3' on Windows)
            baudrate: Serial communication speed
        """
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.use_serial = use_serial
        self.port = port
        self.baudrate = baudrate
        
        # Statistics
        self.current_gesture = None
        self.last_command_sent = None
        self.fps_clock = time.time()
        self.frame_count = 0
        
    def calculate_finger_distance(self, point1, point2):
        """Calculate Euclidean distance between two points."""
        return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def is_finger_extended(self, landmarks, finger_tip_idx, finger_pip_idx):
        """
        Check if a finger is extended (tip is above PIP joint).
        
        Args:
            landmarks: Hand landmarks from MediaPipe
            finger_tip_idx: Index of finger tip
            finger_pip_idx: Index of PIP (middle) joint
            
        Returns:
            True if finger is extended, False otherwise
        """
        tip_y = landmarks[finger_tip_idx].y
        pip_y = landmarks[finger_pip_idx].y
        return tip_y < pip_y
    
    def detect_gesture(self, hand_landmarks):
        """
        Detect gesture from hand landmarks.
        
        Hand landmark indices:
        - 0: Wrist
        - 4, 8, 12, 16, 20: Finger tips (Thumb, Index, Middle, Ring, Pinky)
        - 3, 7, 11, 15, 19: Finger PIP joints
        
        Returns:
            Gesture name (string) or None if no clear gesture
        """
        lm = hand_landmarks.landmark
        
        # Extract finger positions (Y coordinate - lower value means higher on screen)
        thumb_tip_y = lm[4].y
        thumb_pip_y = lm[3].y
        index_tip_y = lm[8].y
        index_pip_y = lm[7].y
        index_tip_x = lm[8].x
        index_mcp_x = lm[5].x
        middle_tip_y = lm[12].y
        middle_pip_y = lm[11].y
        ring_tip_y = lm[16].y
        ring_pip_y = lm[15].y
        pinky_tip_y = lm[20].y
        pinky_pip_y = lm[19].y
        
        # Count extended fingers
        thumb_extended = self.is_finger_extended(lm, 4, 3)
        index_extended = self.is_finger_extended(lm, 8, 7)
        middle_extended = self.is_finger_extended(lm, 12, 11)
        ring_extended = self.is_finger_extended(lm, 16, 15)
        pinky_extended = self.is_finger_extended(lm, 20, 19)
        
        fingers_extended = sum([thumb_extended, index_extended, middle_extended, 
                               ring_extended, pinky_extended])
        
        # Gesture detection logic
        
        # 1. OPEN_PALM: All fingers extended (5 fingers open)
        if fingers_extended >= 4:
            return 'OPEN_PALM'
        
        # 2. THUMB_UP: Only thumb extended, hand vertical
        if thumb_extended and not index_extended and not middle_extended and \
           fingers_extended == 1:
            # Check if hand is in vertical position (wrist below thumb)
            if lm[0].y < lm[4].y:  # Wrist above thumb tip
                return 'THUMB_UP'
        
        # 3. THUMB_DOWN: Only thumb extended, hand inverted
        if thumb_extended and not index_extended and not middle_extended and \
           fingers_extended == 1:
            # Check if hand is inverted (wrist above thumb when inverted)
            if lm[0].y > lm[4].y:  # Wrist below thumb tip (inverted)
                return 'THUMB_DOWN'
        
        # 4. INDEX_LEFT: Only index finger extended, pointing left
        if index_extended and not thumb_extended and not middle_extended and \
           fingers_extended == 1:
            if index_tip_x < index_mcp_x:  # Index tip to the left of hand center
                return 'INDEX_LEFT'
        
        # 5. INDEX_RIGHT: Only index finger extended, pointing right
        if index_extended and not thumb_extended and not middle_extended and \
           fingers_extended == 1:
            if index_tip_x > index_mcp_x:  # Index tip to the right of hand center
                return 'INDEX_RIGHT'
        
        return None
    
    def draw_info(self, frame, gesture, landmarks=None):
        """
        Draw gesture info and landmarks on frame.
        
        Args:
            frame: Input video frame
            gesture: Current detected gesture
            landmarks: Hand landmarks (optional)
        """
        h, w, c = frame.shape
        
        # Draw landmarks if available
        if landmarks:
            mp_drawing.draw_landmarks(
                frame,
                landmarks,
                mp_hands.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color=COLORS['BLUE'], thickness=2),
                mp_drawing.DrawingSpec(color=COLORS['YELLOW'], thickness=2)
            )
        
        # Display gesture status
        if gesture:
            command = GESTURE_COMMANDS.get(gesture, 'UNKNOWN')
            cv2.putText(frame, f"Gesture: {gesture}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, COLORS['GREEN'], 2)
            cv2.putText(frame, f"Command: {command}", (10, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, COLORS['GREEN'], 2)
        else:
            cv2.putText(frame, "No gesture detected", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, COLORS['RED'], 2)
        
        # Display FPS
        self.frame_count += 1
        if self.frame_count % 10 == 0:
            elapsed = time.time() - self.fps_clock
            self.fps = 10 / elapsed
            self.fps_clock = time.time()
        
        if hasattr(self, 'fps'):
            cv2.putText(frame, f"FPS: {self.fps:.1f}", (w - 150, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLORS['BLUE'], 2)
        
        # Display last command info
        if self.last_command_sent:
            cv2.putText(frame, f"Last Command: {self.last_command_sent}", 
                       (10, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                       COLORS['YELLOW'], 2)
    
    def run(self):
        """
        Main loop: capture video, detect gestures, send commands.
        Press 'q' to quit, 's' to toggle serial/HTTP mode.
        """
        print("=" * 60)
        print("Hand Gesture Robot Control System")
        print("=" * 60)
        print("\nGestures:")
        for gesture, command in GESTURE_COMMANDS.items():
            print(f"  {gesture:15} -> {command}")
        print("\nControls:")
        print("  Press 'q': Quit")
        print("  Press 's': Toggle serial/HTTP mode")
        print("\n" + "=" * 60 + "\n")
        
        if self.use_serial:
            print(f"Serial Mode: {self.port} at {self.baudrate} baud")
        else:
            print("HTTP Mode: Sending commands via HTTP (not implemented)")
        
        while True:
            success, frame = self.cap.read()
            if not success:
                print("Failed to capture frame")
                break
            
            # Flip frame for selfie-view
            frame = cv2.flip(frame, 1)
            h, w, c = frame.shape
            
            # Convert frame to RGB (MediaPipe requires RGB)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Detect hand
            results = hands.process(rgb_frame)
            
            current_gesture = None
            
            if results.multi_hand_landmarks and results.multi_handedness:
                # Get the first detected hand
                hand_landmarks = results.multi_hand_landmarks[0]
                
                # Detect gesture
                current_gesture = self.detect_gesture(hand_landmarks)
                gesture_history.append(current_gesture)
                
                # Get consensus gesture over history
                if len(gesture_history) >= GESTURE_THRESHOLD:
                    gesture_counts = {}
                    for g in gesture_history:
                        if g:
                            gesture_counts[g] = gesture_counts.get(g, 0) + 1
                    
                    if gesture_counts:
                        consensus_gesture = max(gesture_counts, key=gesture_counts.get)
                        
                        # Send command if gesture changed
                        if consensus_gesture != self.current_gesture:
                            self.current_gesture = consensus_gesture
                            command = GESTURE_COMMANDS.get(consensus_gesture, 'UNKNOWN')
                            self.last_command_sent = command
                            
                            print(f"[{time.strftime('%H:%M:%S')}] Gesture detected: "
                                  f"{consensus_gesture:15} -> Sending: {command}")
                            
                            # Send command to ESP32
                            send_command_to_robot(
                                command, 
                                use_serial=self.use_serial,
                                port=self.port,
                                baudrate=self.baudrate
                            )
                
                # Draw landmarks on frame
                self.draw_info(frame, current_gesture, hand_landmarks)
            else:
                gesture_history.append(None)
                if self.current_gesture is not None:
                    self.current_gesture = None
                self.draw_info(frame, None)
            
            # Display frame
            cv2.imshow('Hand Gesture Robot Control', frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("\nExiting...")
                break
            elif key == ord('s'):
                self.use_serial = not self.use_serial
                mode = "Serial" if self.use_serial else "HTTP"
                print(f"Switched to {mode} mode")
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        hands.close()


def main():
    """Main entry point."""
    # Create gesture detector instance
    # Note: Default serial port is COM3 - change this based on your system
    detector = GestureDetector(
        camera_index=0,
        use_serial=True,  # Set to False to use HTTP instead
        port='COM3',      # Change to your ESP32 serial port
        baudrate=115200
    )
    
    # Run gesture detection
    detector.run()


if __name__ == '__main__':
    main()
