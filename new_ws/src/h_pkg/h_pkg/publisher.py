import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class hello(Node):
    def __init__(self):
        super().__init__("Publsihing_info")
        self.publisher = self.create_publisher(String, "info", 10)
        self.timer = self.create_timer(1,self.timercallback)
        self.i = 1

    def timercallback(self):
        msg = String()
        msg.data = f"printing hello {self.i}"
        self.i += 1
        self.publisher.publish(msg)

def main(args = None):
        rclpy.init(args = args)
        publisher = hello()
        rclpy.spin(publisher)
        publisher.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()


        
        