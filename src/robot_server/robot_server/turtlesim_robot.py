#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
import time
import math

from geometry_msgs.msg import Twist
from std_srvs.srv import Empty
from turtlesim.srv import TeleportAbsolute, SetPen
from robot_server.config_manager import get_value


class TurtlesimRobot(Node):
    def __init__(self):
        super().__init__('turtlesim_robot')
        self.vel_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

        self.reset_client = self.create_client(Empty, '/reset')
        self.reset_client.wait_for_service(timeout_sec=5.0)

        self.clear_client = self.create_client(Empty, '/clear')
        self.clear_client.wait_for_service(timeout_sec=5.0)

        self.teleport_client = self.create_client(
            TeleportAbsolute, '/turtle1/teleport_absolute'
        )
        self.teleport_client.wait_for_service(timeout_sec=5.0)

        self.pen_client = self.create_client(SetPen, '/turtle1/set_pen')
        self.pen_client.wait_for_service(timeout_sec=5.0)

        self.reset_client.call_async(Empty.Request())
        time.sleep(1)

        self.get_logger().info('TurtlesimRobot ready!')

    def pen_up(self):
        req = SetPen.Request()
        req.r = 255
        req.g = 255
        req.b = 255
        req.width = 2
        req.off = 1
        self.pen_client.call_async(req)
        time.sleep(0.3)

    def pen_down(self):
        req = SetPen.Request()
        req.r = 255
        req.g = 255
        req.b = 255
        req.width = 2
        req.off = 0
        self.pen_client.call_async(req)
        time.sleep(0.3)

    def clear_screen(self):
        self.pen_up()
        self.clear_client.call_async(Empty.Request())
        time.sleep(0.5)

    def teleport(self, x, y, theta):
        self.pen_up()
        req = TeleportAbsolute.Request()
        req.x = float(x)
        req.y = float(y)
        req.theta = float(theta)
        self.teleport_client.call_async(req)
        time.sleep(0.8)
        self.pen_down()

    def forward(self, speed, duration):
        twist = Twist()
        twist.linear.x = float(speed)
        twist.angular.z = 0.0
        end_time = time.time() + duration
        while time.time() < end_time:
            self.vel_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.05)
        self.vel_pub.publish(Twist())
        time.sleep(0.3)

    def turn(self, angle_deg, angular_speed):
        angle_rad = math.radians(angle_deg)
        duration = abs(angle_rad) / float(angular_speed)
        twist = Twist()
        twist.linear.x = 0.0
        twist.angular.z = float(angular_speed) if angle_rad > 0 else -float(angular_speed)
        end_time = time.time() + duration
        while time.time() < end_time:
            self.vel_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.05)
        self.vel_pub.publish(Twist())
        time.sleep(0.3)

    def move_circle(self):
        self.get_logger().info('Drawing circle...')
        # Read from config every time — live updates
        speed = get_value('circle_speed')
        angular = get_value('circle_angular')
        duration = (2 * math.pi) / angular
        self.get_logger().info(
            f'Circle — speed:{speed} angular:{angular} duration:{duration:.2f}s'
        )
        self.clear_screen()
        self.teleport(5.5, 5.5, 0.0)
        twist = Twist()
        twist.linear.x = float(speed)
        twist.angular.z = float(angular)
        end_time = time.time() + duration
        while time.time() < end_time:
            self.vel_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.05)
        self.vel_pub.publish(Twist())
        self.get_logger().info('Circle done.')

    def move_square(self):
        self.get_logger().info('Drawing square...')
        speed = get_value('linear_speed')
        angular = get_value('angular_speed')
        duration = get_value('side_duration')
        self.get_logger().info(
            f'Square — speed:{speed} angular:{angular} duration:{duration}'
        )
        self.clear_screen()
        self.teleport(3.5, 3.5, 0.0)
        for side in range(4):
            self.get_logger().info(f'Square side {side + 1}/4')
            self.forward(speed=speed, duration=duration)
            self.turn(90, angular)
        self.get_logger().info('Square done.')

    def move_triangle(self):
        self.get_logger().info('Drawing triangle...')
        speed = get_value('linear_speed')
        angular = get_value('angular_speed')
        duration = get_value('side_duration')
        self.get_logger().info(
            f'Triangle — speed:{speed} angular:{angular} duration:{duration}'
        )
        self.clear_screen()
        self.teleport(3.5, 3.0, 0.0)
        for side in range(3):
            self.get_logger().info(f'Triangle side {side + 1}/3')
            self.forward(speed=speed, duration=duration)
            self.turn(120, angular)
        self.get_logger().info('Triangle done.')

    def move_parallelogram(self):
        self.get_logger().info('Drawing parallelogram...')
        speed = get_value('linear_speed')
        angular = get_value('angular_speed')
        duration = get_value('side_duration')
        self.get_logger().info(
            f'Parallelogram — speed:{speed} angular:{angular} duration:{duration}'
        )
        self.clear_screen()
        self.teleport(3.0, 3.5, 0.0)
        for i in range(2):
            self.get_logger().info(f'Parallelogram pass {i + 1}/2')
            self.forward(speed=speed, duration=duration)
            self.turn(60, angular)
            self.forward(speed=speed, duration=duration / 1.5)
            self.turn(120, angular)
        self.get_logger().info('Parallelogram done.')
