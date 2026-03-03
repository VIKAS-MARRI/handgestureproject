"""
Command Communication Module
Sends control commands to ESP32 via Serial or HTTP.
"""

import serial
import requests
import time
import sys


class SerialCommunicator:
    """Handles serial communication with ESP32."""
    
    def __init__(self, port='COM3', baudrate=115200, timeout=1):
        """
        Initialize serial connection.
        
        Args:
            port: Serial port name (e.g., 'COM3' on Windows, '/dev/ttyUSB0' on Linux)
            baudrate: Communication speed (ESP32 typically uses 115200)
            timeout: Read timeout in seconds
        """
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial_conn = None
        self.connected = False
        self.connect()
    
    def connect(self):
        """Establish serial connection with ESP32."""
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout,
                write_timeout=self.timeout
            )
            
            # Wait for serial connection to stabilize
            time.sleep(2)
            
            self.connected = True
            print(f"✓ Serial connection established on {self.port} at {self.baudrate} baud")
            return True
        
        except serial.SerialException as e:
            print(f"✗ Failed to connect to {self.port}")
            print(f"  Error: {e}")
            print("\n  Troubleshooting:")
            print("  1. Check if ESP32 is connected via USB")
            print("  2. Install USB drivers (CH340 or CP2102 depending on your board)")
            print("  3. Verify the correct COM port in Device Manager (Windows)")
            print("  4. Try a different USB cable")
            self.connected = False
            return False
    
    def send_command(self, command):
        """
        Send command to ESP32.
        
        Args:
            command: Command string (e.g., 'FORWARD', 'STOP')
            
        Returns:
            True if successful, False otherwise
        """
        if not self.connected:
            print(f"✗ Not connected to ESP32")
            return False
        
        try:
            # Add newline character as terminator
            message = command.strip() + '\n'
            self.serial_conn.write(message.encode('utf-8'))
            print(f"→ Sent: {command}")
            
            # Optional: Read acknowledgment from ESP32
            if self.serial_conn.in_waiting:
                response = self.serial_conn.readline().decode('utf-8', errors='ignore')
                if response:
                    print(f"← Received: {response.strip()}")
            
            return True
        
        except serial.SerialException as e:
            print(f"✗ Send failed: {e}")
            self.connected = False
            return False
    
    def close(self):
        """Close serial connection."""
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()
            self.connected = False
            print("Serial connection closed")


class HTTPCommunicator:
    """Handles HTTP communication with ESP32."""
    
    def __init__(self, esp32_ip='192.168.1.100', esp32_port=80):
        """
        Initialize HTTP connection.
        
        Args:
            esp32_ip: IP address of ESP32
            esp32_port: HTTP server port on ESP32
        """
        self.esp32_url = f"http://{esp32_ip}:{esp32_port}"
        self.connected = self.check_connection()
    
    def check_connection(self):
        """Check if ESP32 is reachable via HTTP."""
        try:
            response = requests.get(f"{self.esp32_url}/status", timeout=2)
            if response.status_code == 200:
                print(f"✓ Connected to ESP32 at {self.esp32_url}")
                return True
        except requests.exceptions.RequestException:
            print(f"✗ Cannot reach ESP32 at {self.esp32_url}")
            print("  Make sure ESP32 is connected to WiFi and the IP address is correct")
        return False
    
    def send_command(self, command):
        """
        Send command to ESP32 via HTTP.
        
        Args:
            command: Command string (e.g., 'FORWARD', 'STOP')
            
        Returns:
            True if successful, False otherwise
        """
        if not self.connected:
            print("✗ Not connected to ESP32 via HTTP")
            return False
        
        try:
            url = f"{self.esp32_url}/command/{command}"
            response = requests.get(url, timeout=2)
            
            if response.status_code == 200:
                print(f"→ Sent: {command}")
                return True
            else:
                print(f"✗ ESP32 returned status code {response.status_code}")
                return False
        
        except requests.exceptions.RequestException as e:
            print(f"✗ HTTP request failed: {e}")
            return False
    
    def close(self):
        """Close HTTP connection (no action needed)."""
        pass


# Global communicator instances
serial_comm = None
http_comm = None


def initialize_serial(port='COM3', baudrate=115200):
    """Initialize serial communicator."""
    global serial_comm
    serial_comm = SerialCommunicator(port=port, baudrate=baudrate)
    return serial_comm.connected


def initialize_http(esp32_ip='192.168.1.100', esp32_port=80):
    """Initialize HTTP communicator."""
    global http_comm
    http_comm = HTTPCommunicator(esp32_ip=esp32_ip, esp32_port=esp32_port)
    return http_comm.connected


def send_command_to_robot(command, use_serial=True, port='COM3', baudrate=115200):
    """
    Send command to robot (via Serial or HTTP).
    
    Args:
        command: Command string ('FORWARD', 'BACKWARD', 'LEFT', 'RIGHT', 'STOP')
        use_serial: If True, use serial; if False, use HTTP
        port: Serial port (used if use_serial=True)
        baudrate: Serial baudrate (used if use_serial=True)
    """
    global serial_comm, http_comm
    
    # Validate command
    valid_commands = ['FORWARD', 'BACKWARD', 'LEFT', 'RIGHT', 'STOP']
    if command not in valid_commands:
        print(f"✗ Invalid command: {command}. Must be one of {valid_commands}")
        return False
    
    if use_serial:
        # Initialize serial connection if not already done
        if serial_comm is None:
            initialize_serial(port=port, baudrate=baudrate)
        
        if serial_comm and serial_comm.connected:
            return serial_comm.send_command(command)
        else:
            print("✗ Serial communicator not initialized")
            return False
    
    else:
        # Initialize HTTP connection if not already done
        if http_comm is None:
            initialize_http()
        
        if http_comm and http_comm.connected:
            return http_comm.send_command(command)
        else:
            print("✗ HTTP communicator not initialized")
            return False


def cleanup():
    """Close all connections."""
    global serial_comm, http_comm
    
    if serial_comm:
        serial_comm.close()
    if http_comm:
        http_comm.close()


# Example test function
def test_serial_connection(port='COM3'):
    """Test serial communication with ESP32."""
    print("Testing Serial Communication With ESP32")
    print("=" * 50)
    
    # Initialize
    if not initialize_serial(port=port):
        print("Failed to initialize serial connection")
        return
    
    # Test commands
    test_commands = ['FORWARD', 'BACKWARD', 'LEFT', 'RIGHT', 'STOP']
    
    print("\nSending test commands:\n")
    for cmd in test_commands:
        send_command_to_robot(cmd, use_serial=True, port=port)
        time.sleep(1)
    
    # Cleanup
    cleanup()
    print("\nTest complete!")


if __name__ == '__main__':
    # Test serial communication if script is run directly
    port = 'COM3'
    if len(sys.argv) > 1:
        port = sys.argv[1]
    
    test_serial_connection(port=port)
