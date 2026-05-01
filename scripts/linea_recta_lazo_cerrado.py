#!/usr/bin/env python3
import rospy
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
from tf.transformations import euler_from_quaternion
import math

# Variables globales
x = 0.0
y = 0.0

def odom_callback(msg):
    global x, y

    x = msg.pose.pose.position.x
    y = msg.pose.pose.position.y

if __name__ == '__main__':
    rospy.init_node('move_straight_closed_loop')

    rospy.Subscriber('/odom', Odometry, odom_callback)
    pub = rospy.Publisher('/cmd_vel', Twist, queue_size=1)

    rospy.sleep(1)

    # posición inicial
    start_x = x
    start_y = y

    target_distance = 1.0
    kp = 0.5
    tolerance = 0.02

    cmd = Twist()
    rate = rospy.Rate(10)

    rospy.loginfo("Iniciando movimiento con lazo cerrado")

    while not rospy.is_shutdown():

        # distancia recorrida
        dx = x - start_x
        dy = y - start_y
        distance = math.sqrt(dx**2 + dy**2)

        # error
        error = target_distance - distance

        if abs(error) < tolerance:
            cmd.linear.x = 0.0
            pub.publish(cmd)
            rospy.loginfo("Objetivo alcanzado (1 metro)")
            break

        # control proporcional
        cmd.linear.x = kp * error
        cmd.angular.z = 0.0

        pub.publish(cmd)

        rospy.loginfo(f"Distancia: {distance}, Error: {error}")

        rate.sleep()
