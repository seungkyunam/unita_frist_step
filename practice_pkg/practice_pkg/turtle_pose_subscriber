#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import math

import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose


class TurtlePoseSubscriber(Node):

    def __init__(self):
        super().__init__('turtle_pose_subscriber')

        self.subscription = self.create_subscription(
            Pose,
            '/turtle1/pose',
            self.listener_callback,
            10
        )

        self.get_logger().info(
            'Turtle pose subscriber started. '
            'Subscribing to /turtle1/pose'
        )

    def listener_callback(self, msg):
        """
        /turtle1/pose 메시지 구성
        msg.x              : 거북이의 x 위치
        msg.y              : 거북이의 y 위치
        msg.theta          : 거북이가 바라보는 방향 [rad]
        msg.linear_velocity: 현재 선속도
        msg.angular_velocity: 현재 각속도
        """

        theta_degrees = math.degrees(msg.theta)

        self.get_logger().info(
            f'Position: x={msg.x:.2f}, y={msg.y:.2f} | '
            f'Heading: {theta_degrees:.2f} deg | '
            f'Linear velocity: {msg.linear_velocity:.2f} | '
            f'Angular velocity: {msg.angular_velocity:.2f}'
        )

        # 터틀심의 화면 범위는 대략 x=0~11, y=0~11
        wall_margin = 1.0

        near_left_wall = msg.x < wall_margin
        near_right_wall = msg.x > 11.0 - wall_margin
        near_bottom_wall = msg.y < wall_margin
        near_top_wall = msg.y > 11.0 - wall_margin

        if (
            near_left_wall
            or near_right_wall
            or near_bottom_wall
            or near_top_wall
        ):
            self.get_logger().warn(
                'The turtle is close to a wall!'
            )


def main(args=None):
    rclpy.init(args=args)

    node = TurtlePoseSubscriber()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        node.get_logger().info(
            'Keyboard interrupt detected. Shutting down node.'
        )

    finally:
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()