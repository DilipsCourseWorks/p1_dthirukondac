#!/usr/bin/env python3

import rospy
import math
from turtlesim.srv import TeleportAbsolute, SetPen
from std_srvs.srv import Empty

teleport_client = None
pen_client = None

def pen_up():
    pen_client(255, 255, 255, 3, 1)
    rospy.sleep(0.1)

def pen_down():
    pen_client(255, 255, 255, 3, 0)
    rospy.sleep(0.1)

def go_to(x, y, theta=0.0):
    """Move with pen UP"""
    pen_up()
    teleport_client(float(x), float(y), float(theta))
    rospy.sleep(0.1)

def draw_to(x, y, theta=0.0):
    """Move with pen DOWN — draws a line"""
    pen_down()
    teleport_client(float(x), float(y), float(theta))
    rospy.sleep(0.1)

def draw_arc(cx, cy, r, start_angle, end_angle, steps=40):
    """
    Draw arc by teleporting through many small steps.
    cx, cy  : center of circle
    r       : radius
    start_angle, end_angle : in radians
    """
    pen_down()
    angles = [start_angle + (end_angle - start_angle) * i / steps
              for i in range(steps + 1)]
    for i, a in enumerate(angles):
        x = cx + r * math.cos(a)
        y = cy + r * math.sin(a)
        teleport_client(float(x), float(y), 0.0)
        rospy.sleep(0.05)

# ─────────────────────────────
#  LETTER D
#  Vertical stroke + right-side semicircle
# ─────────────────────────────
def draw_D(ox, oy, h=3.5):
    r = h / 2.0
    cx = ox                  # center of arc is on the vertical stroke
    cy = oy + r              # vertically centered

    # Stroke 1: vertical line bottom → top
    go_to(ox, oy)
    draw_to(ox, oy + h)

    # Stroke 2: semicircle on the right
    # Start at top (ox, oy+h) = angle 90 deg
    # End at bottom (ox, oy)  = angle -90 deg (clockwise)
    draw_arc(cx, cy, r,
             start_angle=math.pi / 2,
             end_angle=-math.pi / 2,
             steps=50)

# ─────────────────────────────
#  LETTER K
#  Vertical stroke + 2 diagonals from midpoint
# ─────────────────────────────
def draw_K(ox, oy, h=3.5, arm=2.2):
    mid_y = oy + h / 2.0

    # Stroke 1: vertical line bottom → top
    go_to(ox, oy)
    draw_to(ox, oy + h)

    # Stroke 2: upper diagonal midpoint → top-right
    go_to(ox, mid_y)
    draw_to(ox + arm, oy + h)

    # Stroke 3: lower diagonal midpoint → bottom-right
    go_to(ox, mid_y)
    draw_to(ox + arm, oy)


def main():
    global teleport_client, pen_client

    rospy.init_node('draw_initials')

    rospy.wait_for_service('/turtle1/teleport_absolute')
    rospy.wait_for_service('/turtle1/set_pen')
    rospy.wait_for_service('/reset')

    teleport_client = rospy.ServiceProxy('/turtle1/teleport_absolute', TeleportAbsolute)
    pen_client      = rospy.ServiceProxy('/turtle1/set_pen', SetPen)
    reset_client    = rospy.ServiceProxy('/reset', Empty)

    reset_client()
    rospy.sleep(1.0)

    rospy.loginfo("Drawing D...")
    draw_D(ox=1.5, oy=3.0, h=3.5)

    rospy.sleep(0.3)

    rospy.loginfo("Drawing K...")
    draw_K(ox=6.0, oy=3.0, h=3.5, arm=2.2)

    rospy.loginfo("Done!")

if __name__ == '__main__':
    main()