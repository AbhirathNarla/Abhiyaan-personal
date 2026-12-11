import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray, Int8
import serial
import struct

class MotorController(Node):
    def __init__(self, serial_port='/dev/ttyACM1', baudrate=115200):
        super().__init__('motor_controller')

        self.serial_port = serial_port
        self.baudrate = baudrate
        self.e_stop_active = False

        # Initialize single serial port
        self.ser = serial.Serial(
            port=self.serial_port,
            baudrate=self.baudrate,
            parity=serial.PARITY_NONE,
            stopbits=1,
            bytesize=8,
            timeout=0.1
        )

        # Open serial port
        for attempt in range(3):
            try:
                if not self.ser.is_open:
                    self.get_logger().info(f"Attempting to open port: {self.ser.port} (Attempt {attempt + 1}/3)")
                    self.ser.open()
                if self.ser.is_open:
                    self.get_logger().info(f"Successfully opened port: {self.ser.port}!")
                    break
            except serial.SerialException as e:
                self.get_logger().error(f"Error opening port {self.ser.port}: {e}")
                if attempt == 2:
                    self.get_logger().error(f"Failed to open port {self.ser.port} after 3 attempts. Shutting down.")
                    rclpy.shutdown()

        # ROS 2 Subscriptions
        self.throttle_subscription = self.create_subscription(
            Float32MultiArray,
            '/throttle',
            self.throttle_callback,
            10
        )
        
        self.e_stop_subscription = self.create_subscription(
            Int8,
            'estop',
            self.e_stop_callback,
            10
        )

    def send_throttle_dma(self, throttle_val: float):
        """
        Packs the 32-bit float throttle value into a framed binary packet suitable for STM32 DMA.
        
        Packet structure:
        - 1 byte:  Header (0xA5)
        - 4 bytes: Float32 (Little-Endian, ARM standard)
        - 1 byte:  Footer (0x5A)
        Total size: 6 bytes
        """
        if not self.ser.is_open:
            self.get_logger().warn("Serial port is not open. Cannot write throttle.")
            return

        try:
            # IEEE 754 float in Little-Endian (<f) wrapped in header and footer
            packet = struct.pack('<B f B', 0xA5, float(throttle_val), 0x5A)
            self.ser.write(packet)
        except serial.SerialException as e:
            self.get_logger().error(f"Serial write error: {e}")

    def throttle_callback(self, msg: Float32MultiArray):
        if self.e_stop_active:
            self.get_logger().warn("E-Stop active! Suppressing throttle command.", throttle_duration_sec=1)
            self.send_throttle_dma(0.0)
            return

        if len(msg.data) > 0:
            throttle_val = msg.data[0]
            self.send_throttle_dma(throttle_val)
        else:
            self.get_logger().warn("Received empty throttle message.")

    def e_stop_callback(self, msg: Int8):
        if msg.data == 1:
            self.e_stop_active = True
            self.get_logger().error("E-STOP ACTIVATED! Setting throttle to 0.")
            self.send_throttle_dma(0.0)
        else:
            self.e_stop_active = False
            self.get_logger().info("E-STOP deactivated.")

    def destroy_node(self):
        if hasattr(self, 'ser') and self.ser.is_open:
            self.send_throttle_dma(0.0)  # Send safety zero before closing
            self.ser.close()
            self.get_logger().info("Serial port closed safely.")
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    motor_controller_node = MotorController(serial_port="/dev/ttyACM1", baudrate=115200)

    try:
        rclpy.spin(motor_controller_node)
    except KeyboardInterrupt:
        pass
    finally:
        motor_controller_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()