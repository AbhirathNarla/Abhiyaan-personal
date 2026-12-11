import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class rec(Node):
    def __init__(self):
        super().__init__("receving_hello")
        self.subscriber = self.create_subscription(String, 'info',self.received,10)

    def received(self, msg):
        self.get_logger().info(f"received {msg.data}")

def main(args = None):
    rclpy.init(args = args)
    subscriber_node = rec()
    rclpy.spin(subscriber_node)
    subscriber_node.destroy_node()
    rclpy.shutdown()
if __name__ == '__main__':
    main()