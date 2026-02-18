#!/usr/bin/env python3

import rospy
import math
import random
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from turtlesim.srv import Spawn, Kill
from std_srvs.srv import Empty

# Global poses
hunter_pose = None
runner_pose = None

# Publishers
hunter_pub = None
runner_pub = None

def hunter_pose_cb(msg):
    global hunter_pose
    hunter_pose = msg

def runner_pose_cb(msg):
    global runner_pose
    runner_pose = msg

def spawn_runner():
    """Spawn runner at random position"""
    rospy.wait_for_service('/spawn')
    spawn = rospy.ServiceProxy('/spawn', Spawn)
    x = random.uniform(1.0, 10.0)
    y = random.uniform(1.0, 10.0)
    theta = random.uniform(0, 2 * math.pi)
    spawn(x, y, theta, 'runner')
    rospy.loginfo(f"Runner spawned at ({x:.2f}, {y:.2f})")

def kill_runner():
    """Kill the runner turtle"""
    rospy.wait_for_service('/kill')
    kill = rospy.ServiceProxy('/kill', Kill)
    try:
        kill('runner')
        rospy.loginfo("Runner killed!")
    except Exception as e:
        rospy.logwarn(f"Could not kill runner: {e}")

def get_distance():
    if hunter_pose is None or runner_pose is None:
        return float('inf')
    dx = hunter_pose.x - runner_pose.x
    dy = hunter_pose.y - runner_pose.y
    return math.sqrt(dx**2 + dy**2)

def move_runner():
    """Runner moves forward always, changes angular velocity every 2 seconds"""
    global runner_pub
    twist = Twist()
    twist.linear.x = 1.0
    twist.angular.z = random.uniform(-1.0, 1.0)
    runner_pub.publish(twist)

def move_hunter():
    """Hunter chases runner using proportional control"""
    global hunter_pub
    if hunter_pose is None or runner_pose is None:
        return

    # Angle to runner
    dx = runner_pose.x - hunter_pose.x
    dy = runner_pose.y - hunter_pose.y
    target_angle = math.atan2(dy, dx)

    # Angle error
    angle_error = target_angle - hunter_pose.theta
    # Normalize to [-pi, pi]
    while angle_error > math.pi:
        angle_error -= 2 * math.pi
    while angle_error < -math.pi:
        angle_error += 2 * math.pi

    twist = Twist()
    # Max linear speed = 1.0, reduce when turning
    twist.linear.x  = min(1.0, get_distance() * 0.5)
    twist.angular.z = angle_error * 2.0   # proportional steering

    hunter_pub.publish(twist)

def main():
    global hunter_pub, runner_pub

    rospy.init_node('hunter_runner')

    # Wait for turtlesim to be ready
    rospy.sleep(1.0)

    # Kill default turtle1, spawn hunter and runner
    rospy.wait_for_service('/kill')
    kill = rospy.ServiceProxy('/kill', Kill)
    try:
        kill('turtle1')
    except:
        pass

    rospy.wait_for_service('/spawn')
    spawn = rospy.ServiceProxy('/spawn', Spawn)

    # Spawn hunter at center
    spawn(5.5, 5.5, 0.0, 'hunter')
    rospy.loginfo("Hunter spawned!")

    # Spawn runner at random position
    spawn_runner()

    # Publishers
    hunter_pub = rospy.Publisher('/hunter/cmd_vel', Twist, queue_size=10)
    runner_pub = rospy.Publisher('/runner/cmd_vel', Twist, queue_size=10)

    # Subscribers
    rospy.Subscriber('/hunter/pose', Pose, hunter_pose_cb)
    rospy.Subscriber('/runner/pose', Pose, runner_pose_cb)

    rospy.sleep(1.0)

    rate = rospy.Rate(10)          # 10 Hz main loop
    runner_timer = rospy.Time.now()

    rospy.loginfo("Hunt begins!")

    while not rospy.is_shutdown():
        now = rospy.Time.now()

        # Change runner direction every 2 seconds
        if (now - runner_timer).to_sec() >= 2.0:
            move_runner()
            runner_timer = now

        # Hunter always chases
        move_hunter()

        # Check catch condition
        dist = get_distance()
        if dist < 1.0:
            rospy.loginfo(f"Runner caught! Distance: {dist:.2f}")
            kill_runner()
            rospy.sleep(0.5)
            spawn_runner()

            # Re-subscribe to new runner pose
            rospy.Subscriber('/runner/pose', Pose, runner_pose_cb)
            runner_pub = rospy.Publisher('/runner/cmd_vel', Twist, queue_size=10)
            rospy.sleep(0.5)
            runner_timer = rospy.Time.now()

        rate.sleep()

if __name__ == '__main__':
    main()