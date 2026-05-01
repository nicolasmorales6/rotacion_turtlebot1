#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from tf.transformations import euler_from_quaternion
import math

x = 0.0
y = 0.0
yaw = 0.0

def odom_callback(msg):
    global x, y, yaw

    x = msg.pose.pose.position.x
    y = msg.pose.pose.position.y

    orientation_q = msg.pose.pose.orientation
    orientation_list = [
        orientation_q.x,
        orientation_q.y,
        orientation_q.z,
        orientation_q.w
    ]
    (_, _, yaw) = euler_from_quaternion(orientation_list)

def normalize(angle):
    return math.atan2(math.sin(angle), math.cos(angle))

def move_linear(distance, pub):
    global x, y

    rate = rospy.Rate(10)
    cmd = Twist()

    start_x = x
    start_y = y

    kp = 0.5
    tolerance = 0.02

    while not rospy.is_shutdown():

        dx = x - start_x
        dy = y - start_y
        dist = math.sqrt(dx**2 + dy**2)

        error = distance - dist

        if abs(error) < tolerance:
            cmd.linear.x = 0.0
            pub.publish(cmd)
            break

        cmd.linear.x = kp * error
        pub.publish(cmd)

        rate.sleep()

def rotate(angle_deg, pub):
    global yaw

    rate = rospy.Rate(10)
    cmd = Twist()

    target = math.radians(angle_deg)
    start_yaw = yaw
    goal = normalize(start_yaw + target)

    kp = 0.8
    tolerance = 0.01

    while not rospy.is_shutdown():

        error = normalize(goal - yaw)

        if abs(error) < tolerance:
            cmd.angular.z = 0.0
            pub.publish(cmd)
            break

        cmd.angular.z = kp * error
        pub.publish(cmd)

        rate.sleep()

if __name__ == '__main__':

    rospy.init_node('movement_menu')

    rospy.Subscriber('/odom', Odometry, odom_callback)
    pub = rospy.Publisher('/cmd_vel', Twist, queue_size=1)

    rospy.sleep(1)

    while not rospy.is_shutdown():

        print("\n===== MENÚ ROBOT =====")
        print("1. Movimiento lineal")
        print("2. Rotación")
        print("3. Salir")

        option = input("Selecciona opción: ")

        if option == "1":
            d = float(input("Distancia (m): "))
            move_linear(d, pub)

        elif option == "2":
            a = float(input("Ángulo (grados): "))
            rotate(a, pub)

        elif option == "3":
            break

        else:
            print("Opción no válida")
