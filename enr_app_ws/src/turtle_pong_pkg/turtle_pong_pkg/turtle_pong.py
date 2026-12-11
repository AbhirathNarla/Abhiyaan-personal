import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from turtlesim.msg import Pose
import math
from turtlesim.srv import TeleportAbsolute
from turtlesim.srv import Spawn


class pingpong(Node):
    def __init__(self):
        super().__init__("tt")

        # Publisher to control turtle1 (ball)
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

        # Publisher for turtle2 (paddle)
        self.publisher1 = self.create_publisher(Twist, '/turtle2/cmd_vel', 10)

        # Subscriber to get pose of turtle1 (ball)
        self.subscriber = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback,  10)

        # Subscriber to get pose of turtle2 (paddle)
        self.subscriber1 = self.create_subscription(Pose, '/turtle2/pose', self.pose_callback1,  10)

        # Timer running every 0.01 sec (main game loop)
        self.timer = self.create_timer(0.01, self.timer_callback)

        self.pose = None

        # Initial velocity command for turtle1
        turtle = Twist()
        turtle.linear.x = 5.0   # constant forward speed
        turtle.angular.z = 0.0  # no rotation 
        self.publisher_.publish(turtle)

        # Clients for teleport services
        self.teleport_client = self.create_client(TeleportAbsolute,'/turtle1/teleport_absolute')
        self.teleport_client1 = self.create_client(TeleportAbsolute,'/turtle2/teleport_absolute')

        # Client to spawn second turtle (paddle)
        self.spawn_client = self.create_client(Spawn, '/spawn')

        # Request to spawn turtle2 at bottom
        req = Spawn.Request()
        req.x = 5.0
        req.y = 1.0
        req.theta = 0.0
        req.name = 'turtle2'

        # Wait until spawn service is available
        while not self.spawn_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info("Waiting for spawn service...")

        # Call spawn service
        spawning = self.spawn_client.call_async(req)

        # Teleport turtle1 (ball) to center with initial angle
        req1 = TeleportAbsolute.Request()
        req1.x = 5.54
        req1.y = 5.54
        req1.theta = 2.3
        self.teleport_client.call_async(req1)

        # Offset used for paddle positioning
        self.sign = 0.5

    # Callback for turtle1 pose
    def pose_callback(self, msg):
        self.pose = msg

    # Callback for turtle2 pose
    def pose_callback1(self, msg):
        self.pose1 = msg


    def timer_callback(self):

        # If pose not yet received, do nothing
        if self.pose == None:
            return

        # Reflection on left and right walls
        if self.pose.x>=10 or self.pose.x<=1:
            req1 = TeleportAbsolute.Request()
            req1.x = self.pose.x
            req1.y = self.pose.y
            req1.theta = math.pi - self.pose.theta  # reflect angle horizontally
            self.teleport_client.call_async(req1)

        # Reflection on top wall
        if self.pose.y>=10:
            req2 = TeleportAbsolute.Request()
            req2.x = self.pose.x    
            req2.y = self.pose.y
            req2.theta = -self.pose.theta  # reflect vertically
            self.teleport_client.call_async(req2)

        # Collision with paddle (turtle2)
        if self.pose.y<=1.3 and self.pose.y>=0.7 and self.pose.x> self.pose1.x-0.3 and self.pose.x <= self.pose1.x+0.3 :
            req2 = TeleportAbsolute.Request()
            req2.x = self.pose.x    
            req2.y = self.pose.y
            req2.theta = -self.pose.theta  # bounce off paddle
            self.teleport_client.call_async(req2)


        # Decide paddle offset direction 
        vx = math.cos(self.pose.theta)
        if vx>0:
            self.sign = 0.5
        else: 
            self.sign = -0.5

        # Move paddle (turtle2) to follow ball in x-direction
        req3 = TeleportAbsolute.Request()
        req3.x = self.pose.x + self.sign
        req3.y = 1.0
        req3.theta = 0.0
        self.teleport_client1.call_async(req3)

        # Continuously move turtle1 forward
        turtle = Twist()
        turtle.linear.x = 5.0
        self.publisher_.publish(turtle)


def main(args = None):
    rclpy.init(args = args)

    # Creating node
    turtpong = pingpong()

    # Keep node running
    rclpy.spin(turtpong)
    
    turtpong.destroy_node()
    rclpy.shutdown()


# Entry point
if __name__ == '__main__':
    main()