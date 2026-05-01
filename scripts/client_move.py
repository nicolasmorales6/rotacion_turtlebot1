#!/usr/bin/env python3
import rospy
from rotacion_turtlebot.srv import MoveDistance

if __name__ == '__main__':

    rospy.init_node('move_client')

    rospy.wait_for_service('/move_distance')

    move_service = rospy.ServiceProxy('/move_distance', MoveDistance)

    while not rospy.is_shutdown():

        dist = float(input("Distancia a mover (m): "))

        response = move_service(dist)

        print(response.message)
