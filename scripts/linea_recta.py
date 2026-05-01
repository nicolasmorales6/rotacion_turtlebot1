#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist

if __name__ == '__main__':
    rospy.init_node('move_straight_open_loop')

    pub = rospy.Publisher('/cmd_vel', Twist, queue_size=1)

    rate = rospy.Rate(10)

    cmd = Twist()

    # velocidad constante hacia delante
    cmd.linear.x = 0.05
    cmd.angular.z = 0.0

    rospy.loginfo("Moviendo robot 1 metro en línea recta (lazo abierto)")

    start_time = rospy.Time.now()
    duration = rospy.Duration(20)  # 20 segundos

    while not rospy.is_shutdown():

        current_time = rospy.Time.now()

        if current_time - start_time < duration:
            pub.publish(cmd)
        else:
            cmd.linear.x = 0.0
            pub.publish(cmd)
            rospy.loginfo("Movimiento terminado")
            break

        rate.sleep()
