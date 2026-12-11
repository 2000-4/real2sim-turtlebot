import math
import re
import time
import serial
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class UltraTurtleNode(Node):
    def __init__(self):
        super().__init__('ultra_turtle_node')
        self.pub1 = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pub2 = self.create_publisher(Twist, '/cmd_vel', 10)
        self.ser = serial.Serial('/dev/ttyACM0', 9600, timeout=0.05)

        self.dist_cm = 200.0
        self.turn_until = 0.0
        self.cooldown_until = 0.0
        self.timer = self.create_timer(0.05, self.update)
        self.get_logger().info('15cm 이내: 제자리 90도 회전 | 20~55cm: 직진 | 밖: 정지')

    def update(self):
        while self.ser.in_waiting > 0:
            line = self.ser.readline().decode('utf-8', errors='ignore').strip()
            if '범위 밖' in line:
                self.dist_cm = 200.0
                continue
            m = re.search(r'[\d.]+', line)
            if m:
                try:
                    self.dist_cm = float(m.group())
                except ValueError:
                    pass

        now = time.time()
        msg = Twist()

        # 15cm 이내로 손을 톡 대면 1초 동안 제자리에서 90도(pi/2 rad) 회전
        if self.dist_cm < 15.0 and now > self.cooldown_until:
            self.turn_until = now + 1.0
            self.cooldown_until = now + 1.5

        if now < self.turn_until:
            msg.linear.x = 0.0
            msg.angular.z = math.pi / 2.0  # 초당 90도 회전
        elif 20.0 <= self.dist_cm <= 55.0:
            msg.linear.x = 1.8
            msg.angular.z = 0.0
        else:
            msg.linear.x = 0.0
            msg.angular.z = 0.0

        self.pub1.publish(msg)
        self.pub2.publish(msg)


def main():
    rclpy.init()
    node = UltraTurtleNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.ser.close()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
