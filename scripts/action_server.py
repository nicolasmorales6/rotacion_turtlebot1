#!/usr/bin/env python3
import rospy
import actionlib
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from tf.transformations import euler_from_quaternion
import math

from rotacion_turtlebot.msg import MoveAction, MoveFeedback, MoveResult

x = y = yaw = 0.0

def odom_cb(msg):
    global x, y, yaw

    x = msg.pose.pose.position.x
    y = msg.pose.pose.position.y

    q = msg.pose.pose.orientation
    (_, _, yaw) = euler_from_quaternion([q.x, q.y, q.z, q.w])

def norm(a):
    return math.atan2(math.sin(a), math.cos(a))

class MoveActionServer:

    def __init__(self):
        self.server = actionlib.SimpleActionServer(
            'move_action',
            MoveAction,
            self.execute,
            False
        )

        self.pub = rospy.Publisher('/cmd_vel', Twist, queue_size=1)
        rospy.Subscriber('/odom', Odometry, odom_cb)

        self.server.start()
        rospy.loginfo("Action Server listo")

    def execute(self, goal):

        feedback = MoveFeedback()
        result = MoveResult()

        rate = rospy.Rate(10)
        cmd = Twist()

        if goal.type == "linear":

            start_x = x
            start_y = y
            target = goal.value

            while not self.server.is_preempt_requested():

                dx = x - start_x
                dy = y - start_y
                dist = math.sqrt(dx**2 + dy**2)

                error = target - dist
                feedback.progress = dist
                feedback.status = "Moviendo lineal"

                self.server.publish_feedback(feedback)

                if abs(error) < 0.02:
                    break

                cmd.linear.x = 0.5 * error
                self.pub.publish(cmd)

                rate.sleep()

        elif goal.type == "rotate":

            target_rad = math.radians(goal.value)
            start_yaw = yaw
            goal_yaw = norm(start_yaw + target_rad)

            while not self.server.is_preempt_requested():

                error = norm(goal_yaw - yaw)

                feedback.progress = abs(error)
                feedback.status = "Rotando"

                self.server.publish_feedback(feedback)

                if abs(error) < 0.01:
                    break

                cmd.angular.z = 0.8 * error
                self.pub.publish(cmd)

                rate.sleep()

        cmd = Twist()
        self.pub.publish(cmd)

        result.success = True
        result.message = "Acción completada"
        self.server.set_succeeded(result)

if __name__ == '__main__':
    rospy.init_node('move_action_server')
    MoveActionServer()
    rospy.spin()
