#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from tf.transformations import euler_from_quaternion
import math

from rotacion_turtlebot.srv import MoveDistance, MoveDistanceResponse

x = 0.0
y = 0.0

def odom_callback(msg):
    global x, y
    x = msg.pose.pose.position.x
    y = msg.pose.pose.position.y

def handle_request(req):

    rospy.loginfo("Servicio recibido: mover %.2f metros", req.distance)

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

        error = req.distance - dist

        if abs(error) < tolerance:
            cmd.linear.x = 0.0
            pub.publish(cmd)
            break

        cmd.linear.x = kp * error
        cmd.angular.z = 0.0

        pub.publish(cmd)
        rate.sleep()

    return MoveDistanceResponse(True, "Movimiento completado")

if __name__ == '__main__':
    rospy.init_node('move_server')

    rospy.Subscriber('/odom', Odometry, odom_callback)
    pub = rospy.Publisher('/cmd_vel', Twist, queue_size=1)

    service = rospy.Service('/move_distance', MoveDistance, handle_request)

    rospy.loginfo("Servidor listo")
    rospy.spin()
