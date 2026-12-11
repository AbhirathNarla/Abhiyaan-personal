import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import serial
import threading

class microcon_comm(Node):
    def __init__(self):
        super().__init__("micron_comm")
        # Publisher to forward data from MCU into the ROS 2 network
        self.micro_to_ros = self.create_publisher(String, "mirco_sent",10)
        # Subscriber to listen for ROS commands meant for the MCU
        self.ros_to_micro = self.create_subscription(String, "ros_sent", self.subscription,10)

        self.port = "/dev/ttyUSB0" #enter port number here
        
        try:
            # Open the physical serial port with a 1-second read timeout
            self.ser = serial.Serial(self.port, 115200, timeout=1)
            self.get_logger().info(f"Connection succcessful with the port : {self.port}")
        except serial.SerialException as e:
            self.get_logger().error(f"Connection failed.\n Error: {e}")
            return
        
        # Start a background thread to read serial data 
        self.receive_thread = threading.Thread(target=self.mcu_serial_sent_data)
        self.receive_thread.daemon = True
        self.receive_thread.start()

    def subscription(self, msg):
        # Add newline for MCU framing and encode string to raw bytes for transmission
        message = msg.data + '\n' 
        self.ser.write(message.encode('utf-8'))
        self.get_logger().info(f"Sent to MCU: {msg.data}")
        

    def mcu_serial_sent_data(self):
        # Continuously checkthe hardware RX  in the background
        while rclpy.ok() and self.ser.is_open:
            if self.ser.in_waiting > 0:
                try:
                    # Read bytes until '\n'and decode to string
                    incoming_data = self.ser.readline().decode('utf-8').strip()
                    if incoming_data:
                        # Package the raw string into a ROS message and publish it
                        msg = String()
                        msg.data = incoming_data
                        self.micro_to_ros.publish(msg)
                        self.get_logger().info(f"Data sent by MCU: {incoming_data}")
                except Exception as e:
                    self.get_logger().error(f"Error in reading serial: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = microcon_comm()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.ser.close()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()