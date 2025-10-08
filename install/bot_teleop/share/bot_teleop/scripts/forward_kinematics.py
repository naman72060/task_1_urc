#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, TransformStamped
from sensor_msgs.msg import JointState
from nav_msgs.msg import Odometry # Often useful to publish Odometry messages too
import tf2_ros
from tf_transformations import quaternion_from_euler
import math

class OdometryPublisher(Node):
    def __init__(self):
        super().__init__('odometry_publisher')

        # --- Parameters ---
        self.declare_parameter('wheel_separation', 0.587) # Adjusted based on your URDF
        self.declare_parameter('wheel_radius', 0.11)
        self.wheel_separation = self.get_parameter('wheel_separation').get_parameter_value().double_value
        self.wheel_radius = self.get_parameter('wheel_radius').get_parameter_value().double_value

        # --- State Variables ---
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0
        self.wheel_positions = {'wheel_4': 0.0, 'wheel_1': 0.0, 'wheel_3': 0.0, 'wheel_2': 0.0}
        self.last_time = self.get_clock().now()

        # --- Publishers and Subscribers ---
        self.subscription = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)

        # --- TF Broadcaster ---
        # This is the crucial part for RViz visualization
        self.tf_broadcaster = tf2_ros.TransformBroadcaster(self)

        self.get_logger().info('Odometry Publisher for 4-wheel robot started.')

    def cmd_vel_callback(self, msg):
        # --- Time Calculation ---
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds / 1e9
        self.last_time = current_time

        # --- Get Velocities from cmd_vel ---
        v_linear = msg.linear.x
        v_angular = msg.angular.z

        # --- Odometry Calculation ---
        # This calculates the new position (x, y) and orientation (theta) of the robot
        delta_x = v_linear * math.cos(self.theta) * dt
        delta_y = v_linear * math.sin(self.theta) * dt
        delta_theta = v_angular * dt

        self.x += delta_x
        self.y += delta_y
        self.theta += delta_theta
        
        # --- Create and Broadcast the TF Transform ---
        t = TransformStamped()
        t.header.stamp = current_time.to_msg()
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_footprint'

        t.transform.translation.x = self.x
        t.transform.translation.y = self.y
        t.transform.translation.z = 0.0

        # Orientation must be in quaternion format
        q = quaternion_from_euler(0, 0, self.theta)
        t.transform.rotation.x = q[0]
        t.transform.rotation.y = q[1]
        t.transform.rotation.z = q[2]
        t.transform.rotation.w = q[3]

        self.tf_broadcaster.sendTransform(t)

        # --- Joint State Calculation and Publishing (as before) ---
        # Calculate wheel velocities for joint_states
        v_right = (v_linear + (self.wheel_separation / 2.0) * v_angular) / self.wheel_radius
        v_left = (v_linear - (self.wheel_separation / 2.0) * v_angular) / self.wheel_radius

        # Update wheel positions (for visualization)
        # Note: In your URDF, wheels 1 & 4 are left, 2 & 3 are right
        self.wheel_positions['wheel_1'] += v_left * dt
        self.wheel_positions['wheel_4'] += v_left * dt
        self.wheel_positions['wheel_2'] += v_right * dt
        self.wheel_positions['wheel_3'] += v_right * dt

        joint_state = JointState()
        joint_state.header.stamp = current_time.to_msg()
        # Ensure the names match your URDF and controller config
        joint_state.name = ['wheel_1', 'wheel_2', 'wheel_3', 'wheel_4'] 
        joint_state.position = [
            self.wheel_positions['wheel_1'],
            self.wheel_positions['wheel_2'],
            self.wheel_positions['wheel_3'],
            self.wheel_positions['wheel_4']
        ]
        joint_state.velocity = [v_left, v_right, v_right, v_left]
        self.joint_pub.publish(joint_state)


def main(args=None):
    rclpy.init(args=args)
    node = OdometryPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()