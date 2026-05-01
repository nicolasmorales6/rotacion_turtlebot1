#!/usr/bin/env python3
import rospy
import actionlib
from rotacion_turtlebot.msg import MoveAction, MoveGoal

if __name__ == '__main__':

    rospy.init_node('move_action_client')

    client = actionlib.SimpleActionClient('move_action', MoveAction)
    client.wait_for_server()

    while not rospy.is_shutdown():

        print("\n1. Lineal")
        print("2. Rotación")
        print("3. Salir")

        op = input("Opción: ")

        if op == "1":
            d = float(input("Distancia: "))

            goal = MoveGoal()
            goal.type = "linear"
            goal.value = d

            client.send_goal(goal)

            client.wait_for_result()
            print(client.get_result().message)

        elif op == "2":
            a = float(input("Ángulo: "))

            goal = MoveGoal()
            goal.type = "rotate"
            goal.value = a

            client.send_goal(goal)

            client.wait_for_result()
            print(client.get_result().message)

        elif op == "3":
            break
