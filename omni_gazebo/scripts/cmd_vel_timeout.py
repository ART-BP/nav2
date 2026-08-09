#!/usr/bin/env python3

import threading

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from rclpy.qos import QoSProfile


class CmdVelTimeout(Node):
    """Forward cmd_vel and emit one stop command when input times out."""

    def __init__(self):
        super().__init__('cmd_vel_timeout')
        self.declare_parameter('timeout', 0.22)
        self.declare_parameter('input_topic', 'cmd_vel')
        self.declare_parameter('output_topic', 'cmd_vel_safe')

        self._timeout = float(self.get_parameter('timeout').value)
        input_topic = str(self.get_parameter('input_topic').value)
        output_topic = str(self.get_parameter('output_topic').value)
        qos = QoSProfile(depth=1)

        self._publisher = self.create_publisher(Twist, output_topic, qos)
        self._subscription = self.create_subscription(
            Twist, input_topic, self._command_callback, qos)
        self._timer = self.create_timer(0.05, self._check_timeout)
        self._lock = threading.Lock()
        self._last_command_ns = None

    def _command_callback(self, message):
        with self._lock:
            self._last_command_ns = self.get_clock().now().nanoseconds
            self._publisher.publish(message)

    def _check_timeout(self):
        with self._lock:
            if self._last_command_ns is None:
                return
            elapsed = (self.get_clock().now().nanoseconds - self._last_command_ns) / 1e9
            if elapsed > self._timeout:
                self._publisher.publish(Twist())
                self._last_command_ns = None
                self.get_logger().debug('cmd_vel timed out; published zero velocity')


def main(args=None):
    rclpy.init(args=args)
    node = CmdVelTimeout()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
