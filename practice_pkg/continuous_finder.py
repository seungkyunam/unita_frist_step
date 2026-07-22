#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from turtlesim.msg import Pose


class ContinuousWallFinder(Node):

    def __init__(self):
        super().__init__('continuous_wall_finder')

        # 터틀심 pose Subscriber
        self.subscription = self.create_subscription(
            Pose,
            '/turtle1/pose',
            self.pose_callback,
            10
        )

        # 터틀심 속도 명령 Publisher
        self.publisher = self.create_publisher(
            Twist,
            '/turtle1/cmd_vel',
            10
        )

        # 10 Hz 제어 타이머
        self.timer = self.create_timer(
            0.1,
            self.timer_callback
        )

        # 상태 머신 초기 상태
        self.state = 'FIND_WALL'

        # 거북이의 현재 자세
        self.current_pose = None

        # 거북이가 바라보는 방향의 벽까지 거리
        self.front_distance = float('inf')

        # 터틀심 공간 범위
        self.world_min_x = 0.0
        self.world_max_x = 11.088889
        self.world_min_y = 0.0
        self.world_max_y = 11.088889

        self.get_logger().info(
            'Continuous Wall Finder for turtlesim has been started'
        )

    def pose_callback(self, msg):
        """
        /turtle1/pose에서 거북이의 위치와 방향을 받아
        현재 바라보는 방향으로 벽까지의 거리를 계산한다.
        """

        self.current_pose = msg

        self.front_distance = self.calculate_front_distance(
            x=msg.x,
            y=msg.y,
            theta=msg.theta
        )

    def calculate_front_distance(self, x, y, theta):
        """
        거북이의 진행 방향으로 직선을 그었을 때
        터틀심 화면 경계와 만나는 지점까지의 거리를 계산한다.

        x(t) = x + t * cos(theta)
        y(t) = y + t * sin(theta)
        """

        direction_x = math.cos(theta)
        direction_y = math.sin(theta)

        candidate_distances = []

        epsilon = 1.0e-6

        # 오른쪽 또는 왼쪽 벽과의 교점 계산
        if abs(direction_x) > epsilon:
            if direction_x > 0.0:
                distance_x = (
                    self.world_max_x - x
                ) / direction_x
            else:
                distance_x = (
                    self.world_min_x - x
                ) / direction_x

            if distance_x >= 0.0:
                candidate_distances.append(distance_x)

        # 위쪽 또는 아래쪽 벽과의 교점 계산
        if abs(direction_y) > epsilon:
            if direction_y > 0.0:
                distance_y = (
                    self.world_max_y - y
                ) / direction_y
            else:
                distance_y = (
                    self.world_min_y - y
                ) / direction_y

            if distance_y >= 0.0:
                candidate_distances.append(distance_y)

        if candidate_distances:
            return min(candidate_distances)

        return float('inf')

    def timer_callback(self):
        # 아직 pose 메시지를 받지 못한 경우
        if self.current_pose is None:
            self.get_logger().warn(
                'Waiting for /turtle1/pose message...',
                throttle_duration_sec=2.0
            )
            return

        cmd = Twist()

        if self.state == 'FIND_WALL':
            if self.front_distance > 4.0:
                # 전진하면서 왼쪽으로 회전하여 벽 탐색
                cmd.linear.x = 0.7
                cmd.angular.z = 0.5

            else:
                self.state = 'MOVE_TO_WALL'

                self.get_logger().info(
                    'Wall found. Moving towards it.'
                )

        elif self.state == 'MOVE_TO_WALL':
            if self.front_distance > 0.5:
                # 발견한 벽을 향해 천천히 전진
                cmd.linear.x = 0.4
                cmd.angular.z = 0.0

            else:
                self.state = 'FIND_NEXT_WALL'

                self.get_logger().info(
                    'Reached wall. Finding next wall.'
                )

        elif self.state == 'FIND_NEXT_WALL':
            # 제자리에서 왼쪽으로 회전
            cmd.linear.x = 0.0
            cmd.angular.z = 0.7

            # 전방 공간이 충분히 열리면 다음 벽 탐색
            if self.front_distance > 4.0:
                self.state = 'FIND_WALL'

                self.get_logger().info(
                    'Found open space. Searching for next wall.'
                )

        self.publisher.publish(cmd)

        heading_degrees = math.degrees(
            self.current_pose.theta
        )

        self.get_logger().info(
            f'State: {self.state} | '
            f'Position: '
            f'({self.current_pose.x:.2f}, '
            f'{self.current_pose.y:.2f}) | '
            f'Heading: {heading_degrees:.1f} deg | '
            f'Front distance: {self.front_distance:.2f} m'
        )

    def stop_turtle(self):
        """노드 종료 시 거북이를 정지시킨다."""

        stop_msg = Twist()

        for _ in range(3):
            self.publisher.publish(stop_msg)


def main(args=None):
    rclpy.init(args=args)

    node = ContinuousWallFinder()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        node.get_logger().info(
            'Keyboard interrupt detected.'
        )

    finally:
        node.stop_turtle()
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()