#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import JointState

class ForwardKinematics(Node):
    def __init__(self):
        super().__init__('forward_kinematics')

        # Declare parameters for robot geometry
        self.declare_parameter('wheel_separation', 0.6)
        self.declare_parameter('wheel_radius', 0.11)

        self.wheel_separation = self.get_parameter('wheel_separation').get_parameter_value().double_value
        self.wheel_radius = self.get_parameter('wheel_radius').get_parameter_value().double_value

        # Subscribe to /cmd_vel
        self.subscription = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10)

        # Publisher for /joint_states
        self.publisher = self.create_publisher(JointState, '/joint_states', 10)

        # Initialize wheel positions (in radians)
        self.wheel_positions = {
            'wheel_4': 0.0,
            'wheel_1': 0.0,
            'wheel_3': 0.0,
            'wheel_2': 0.0
        }

        # For time integration
        self.last_time = self.get_clock().now()

        self.get_logger().info('Forward Kinematics for 4-wheel robot started.')

    def cmd_vel_callback(self, msg):
        v = msg.linear.x
        w = msg.angular.z
        v_left = (v - (self.wheel_separation / 2.0) * w) / self.wheel_radius
        v_right = (v + (self.wheel_separation / 2.0) * w) / self.wheel_radius
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds / 1e9
        self.last_time = current_time
        self.wheel_positions['wheel_4'] += v_left * dt
        self.wheel_positions['wheel_1'] += v_left * dt
        self.wheel_positions['wheel_3'] += v_right * dt
        self.wheel_positions['wheel_2'] += v_right * dt
        joint_state = JointState()
        joint_state.header.stamp = current_time.to_msg()
        joint_state.name = ['wheel_4', 'wheel_1', 'wheel_3', 'wheel_2']
        joint_state.position = [
            self.wheel_positions['wheel_4'],
            self.wheel_positions['wheel_1'],
            self.wheel_positions['wheel_3'],
            self.wheel_positions['wheel_2']
        ]
        joint_state.velocity = [v_left, v_left, v_right, v_right]

        self.publisher.publish(joint_state)


def main(args=None):
    rclpy.init(args=args)
    node = ForwardKinematics()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
