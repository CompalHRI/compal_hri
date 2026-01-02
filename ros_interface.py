import numpy as np
import dataclasses
import threading
import traceback
import sys

from light_control import LightController

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

class ROSInterface():
    def __init__(self):

        rclpy.init()
        self.ros_node = rclpy.create_node('ros_handler_node')
        self.odom_sub = self.ros_node.create_subscription(
            Odometry,
            '/odometry',
            self.odom_callback,
            10
        )
        self.cmd_vel_sub = self.ros_node.create_subscription(
            Odometry,
            '/cmd_vel_nav',
            self.cmd_callback,
            10
        )
        self.ros_spin_thread = threading.Thread(target=rclpy.spin,args=(self.ros_node,), daemon=True)
        self.ros_spin_thread.start()

        self.amr_linear_vel = 0
        self.amr_angular_vel = 0

        self.cmd_vel_x = 0
        self.cmd_vel_z = 0

        ## Light control ## 
        self.light_control = LightController()

    def odom_callback(self, msg: Odometry):
        self.amr_linear_vel = msg.twist.twist.linear.x 
        self.amr_angular_vel = msg.twist.twist.angular.z

    def cmd_callback(self, msg: Twist):
        self.cmd_vel_x = msg.linear.x
        self.cmd_vel_z = msg.angular.z

    def getCmdVel(self):
        """Return command vel from navigation system"""
        return self.cmd_vel_x, self.cmd_vel_z
    
    def getOdomState(self):
        """Return robot current vel from odom estimator"""
        return self.amr_linear_vel, self.amr_angular_vel
    
    def enableLightMatrix(self):
        self.light_control.enable_light_matrix()

    def showAMRStatus(self):
        cmd_vel_x, cmd_vel_z = self.getCmdVel()
        amr_vel_x, amr_vel_z = self.getOdomState()
        print(f'cmd vel x: {cmd_vel_x}, cmd vel z: {cmd_vel_z}')
        print(f'amr vel x: {amr_vel_x}, amr_vel_z: {amr_vel_z}')
    
    def close(self):
        self.ros_node.destroy_node()
        rclpy.shutdown()

def main():
    ros_interface = ROSInterface()
    command_dict = {
        "light": ros_interface.enableLightMatrix,
        "show": ros_interface.showAMRStatus,
    }

    while True:        
        try:
            cmd = input("CMD :")
            if cmd in command_dict:
                command_dict[cmd]()
            elif cmd == "exit":
                ros_interface.close()
                break

        except Exception as e:
            traceback.print_exc()
            break
    sys.exit(0)
if __name__ == '__main__':
    main()