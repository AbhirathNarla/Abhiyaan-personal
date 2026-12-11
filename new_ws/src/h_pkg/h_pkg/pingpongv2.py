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
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.publisher1 = self.create_publisher(Twist, '/turtle2/cmd_vel', 10)
        self.subscriber = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback,  10)
        self.subscriber1 = self.create_subscription(Pose, '/turtle2/pose', self.pose_callback1,  10)
        self.timer = self.create_timer(0.01, self.timer_callback)
        self.pose = None
        turtle = Twist()
        turtle.linear.x = 5.0
        turtle.angular.z = 0.0
        self.publisher_.publish(turtle)
        self.teleport_client = self.create_client(TeleportAbsolute,'/turtle1/teleport_absolute')
        self.teleport_client1 = self.create_client(TeleportAbsolute,'/turtle2/teleport_absolute')
        self.spawn_client = self.create_client(Spawn, '/spawn')
        req = Spawn.Request()
        req.x = 5.0
        req.y = 1.0
        req.theta = 0.0
        req.name = 'turtle2'
        while not self.spawn_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info("Waiting for spawn service...")
        spawning = self.spawn_client.call_async(req)
        req1 = TeleportAbsolute.Request()
        req1.x = 5.54
        req1.y = 5.54
        req1.theta = 2.3
        self.teleport_client.call_async(req1)
        self.sign = 0.5

    def pose_callback(self, msg):
        self.pose = msg
    def pose_callback1(self, msg):
        self.pose1 = msg


    def timer_callback(self):

        if self.pose == None:
            return
        if self.pose.x>=10 or self.pose.x<=1:
            req1 = TeleportAbsolute.Request()
            req1.x = self.pose.x
            req1.y = self.pose.y
            req1.theta = math.pi - self.pose.theta
            self.teleport_client.call_async(req1)

        if self.pose.y>=10:
            req2 = TeleportAbsolute.Request()
            req2.x = self.pose.x    
            req2.y = self.pose.y
            req2.theta = -self.pose.theta
            self.teleport_client.call_async(req2)

        if self.pose.y<=1.3 and self.pose.y>=0.7 and self.pose.x> self.pose1.x-0.3 and self.pose.x <= self.pose1.x+0.3 :
            req2 = TeleportAbsolute.Request()
            req2.x = self.pose.x    
            req2.y = self.pose.y
            req2.theta = -self.pose.theta
            self.teleport_client.call_async(req2)



        if self.pose.theta>0:
            self.sign = 0.5
        else: self.sign = +0.5

        req3 = TeleportAbsolute.Request()
        req3.x = self.pose.x + self.sign
        req3.y = 1.0
        req3.theta = 0.0
        self.teleport_client1.call_async(req3)

        turtle = Twist()
        turtle.linear.x = 5.0
        self.publisher_.publish(turtle)

def main(args = None):
    rclpy.init(args = args)
    turtpong = pingpong()
    rclpy.spin(turtpong)        
    turtpong.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()


        

        

        

        

            
        
