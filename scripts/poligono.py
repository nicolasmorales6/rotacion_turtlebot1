#!/usr/bin/env python3
import rospy
import math
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from tf.transformations import euler_from_quaternion

x = 0.0
y = 0.0
yaw = 0.0

def odom_cb(msg):
    global x, y, yaw

    x = msg.pose.pose.position.x
    y = msg.pose.pose.position.y

    q = msg.pose.pose.orientation
    (_, _, yaw) = euler_from_quaternion([q.x, q.y, q.z, q.w])

def normalize(a):
    return math.atan2(math.sin(a), math.cos(a))

def move(L, pub):
    global x, y

    start_x = x
    start_y = y

    kp = 0.6
    tol = 0.02

    cmd = Twist()
    rate = rospy.Rate(10)

    while not rospy.is_shutdown():

        dist = math.sqrt((x - start_x)**2 + (y - start_y)**2)
        error = L - dist

        if abs(error) < tol:
            break

        cmd.linear.x = kp * error
        pub.publish(cmd)
        rate.sleep()

    cmd.linear.x = 0
    pub.publish(cmd)

def rotate(angle_deg, pub):
    global yaw

    target = math.radians(angle_deg)
    start = yaw
    goal = normalize(start + target)

    kp = 0.8
    tol = 0.01

    cmd = Twist()
    rate = rospy.Rate(10)

    while not rospy.is_shutdown():

        error = normalize(goal - yaw)

        if abs(error) < tol:
            break

        cmd.angular.z = kp * error
        pub.publish(cmd)
        rate.sleep()

    cmd.angular.z = 0
    pub.publish(cmd)

if __name__ == '__main__':

    rospy.init_node('polygon_drawer')

    rospy.Subscriber('/odom', Odometry, odom_cb)
    pub = rospy.Publisher('/cmd_vel', Twist, queue_size=1)

    rospy.sleep(1)

    L = float(input("Longitud del lado (m): "))
    N = int(input("Número de lados: "))

    angle = 360.0 / N

    rospy.loginfo(f"Dibujando polígono de {N} lados")

    for i in range(N):

        rospy.loginfo(f"Lado {i+1}")

        move(L, pub)
        rotate(angle, pub)

    rospy.loginfo("Polígono completado")
