#!/usr/bin/env python3
import rospy
from nav_msgs.msg import Odometry
from tf.transformations import euler_from_quaternion
from geometry_msgs.msg import Twist
import math

def get_yaw_from_odom(msg):
    orientation_q = msg.pose.pose.orientation
    orientation_list = [orientation_q.x, orientation_q.y, orientation_q.z, orientation_q.w]
    (_, _, yaw) = euler_from_quaternion(orientation_list)
    return yaw

def normalize_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))

if __name__ == '__main__':
    rospy.init_node('rotate_robot')

    pub = rospy.Publisher('/cmd_vel', Twist, queue_size=1)

    rospy.loginfo("Esperando datos de /odom...")
    
    # Obtener orientación inicial (IMPORTANTE)
    msg = rospy.wait_for_message('/odom', Odometry)
    initial_yaw = get_yaw_from_odom(msg)

    # Entrada por teclado
    target_deg = float(input("Introduce el ángulo de giro (grados): "))
    target_rad = math.radians(target_deg)

    # Objetivo relativo
    goal_yaw = normalize_angle(initial_yaw + target_rad)

    kp = 0.8
    tolerance = 0.01

    rate = rospy.Rate(10)
    cmd = Twist()

    while not rospy.is_shutdown():
        msg = rospy.wait_for_message('/odom', Odometry)
        current_yaw = get_yaw_from_odom(msg)

        error = normalize_angle(goal_yaw - current_yaw)

        if abs(error) < tolerance:
            cmd.angular.z = 0
            pub.publish(cmd)
            rospy.loginfo("Giro completado")
            break

        # Control proporcional
        cmd.angular.z = max(min(kp * error, 0.5), -0.5)
        pub.publish(cmd)

        rospy.loginfo(f"Error: {error}")
        rate.sleep()
