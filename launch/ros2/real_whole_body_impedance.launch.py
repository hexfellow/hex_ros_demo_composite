#!/usr/bin/env python3
# -*- coding:utf-8 -*-
################################################################
# Copyright 2026 taigong26. All rights reserved.
# Author: taigong26 thetaigon@qq.com
# Date  : 2026-09-11
################################################################

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import GroupAction
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.substitutions import PathJoinSubstitution
from launch.substitutions import PythonExpression
from launch_ros.actions import PushRosNamespace
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    arm_pkg_path = FindPackageShare('hex_ros_robot_arm')
    arm_impedance_pkg_path = FindPackageShare('hex_ros_demo_arm_impedance')
    chassis_pkg_path = FindPackageShare('hex_ros_robot_chassis')
    chassis_impedance_pkg_path = FindPackageShare(
        'hex_ros_demo_chassis_impedance')
    joystick_pkg_path = FindPackageShare('hex_ros_teleop_joystick')
    keyboard_pkg_path = FindPackageShare('hex_ros_teleop_keyboard')

    chassis_host_arg = DeclareLaunchArgument(
        name='chassis_robot_host',
        default_value='192.168.1.100',
        description='Chassis controller IP address')
    chassis_port_arg = DeclareLaunchArgument(
        name='chassis_robot_port',
        default_value='8439',
        description='Chassis controller WebSocket port')

    # both arms are the same model: selects the drivers and the URDF
    model_urdf_arg = DeclareLaunchArgument(
        name='model_urdf',
        default_value='',
        description='Dynamics URDF path; empty selects hex_ros_urdf_<robot_type>')
    robot_type_arg = DeclareLaunchArgument(
        name='robot_type',
        default_value='firefly_y6_h2_40',
        choices=['archer_y6', 'firefly_y6', 'firefly_y6_h2_40'],
        description='Robot arm type: archer or firefly')
    left_host_arg = DeclareLaunchArgument(
        name='left_robot_host',
        default_value='192.168.1.100',
        description='Left robot controller IP address')
    left_port_arg = DeclareLaunchArgument(
        name='left_robot_port',
        default_value='8439',
        description='Left robot controller WebSocket port')
    left_grip_arg = DeclareLaunchArgument(
        name='left_robot_grip_type',
        default_value='empty',
        choices=['gp100', 'gp80', 'gr100', 'empty'],
        description='Left robot grip type')

    right_host_arg = DeclareLaunchArgument(
        name='right_robot_host',
        default_value='192.168.1.100',
        description='Right robot controller IP address')
    right_port_arg = DeclareLaunchArgument(
        name='right_robot_port',
        default_value='9439',
        description='Right robot controller WebSocket port')
    right_grip_arg = DeclareLaunchArgument(
        name='right_robot_grip_type',
        default_value='empty',
        choices=['gp100', 'gp80', 'gr100', 'empty'],
        description='Right robot grip type')
    
    use_cmd_arg = DeclareLaunchArgument(
        name='use_cmd',
        default_value='true',
        choices=['true', 'false'],
        description='Flag to use command topic')
    
    rviz_arg = DeclareLaunchArgument(
        name='rviz',
        default_value='true',
        choices=['true', 'false'],
        description='Flag to start the composite RViz configuration')
    

    chassis_driver_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([chassis_pkg_path, 'maver.launch.py'])),
        launch_arguments={
            'robot_host': LaunchConfiguration('chassis_robot_host'),
            'robot_port': LaunchConfiguration('chassis_robot_port'),
            'rviz': LaunchConfiguration('rviz'),
        }.items(),
    )
    chassis_impedance_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                chassis_impedance_pkg_path,
                'chassis_impedance_maver_x4.launch.py',
            ])),
        launch_arguments={'use_sim_time': 'false'}.items(),
    )
    joystick_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [joystick_pkg_path, 'teleop_joystick.launch.py'])),
        launch_arguments={
            'use_cmd': LaunchConfiguration('use_cmd'),
            'cmd_topic': '/chassis/cmd_vel',
        }.items(),
    )
    keyboard_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [keyboard_pkg_path, 'teleop_keyboard.launch.py'])))

    robot_file = PythonExpression(
        ['"', LaunchConfiguration('robot_type'), '.launch.py"'])
    left_driver_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([arm_pkg_path, robot_file])),
        launch_arguments={
            'robot_host': LaunchConfiguration('left_robot_host'),
            'robot_port': LaunchConfiguration('left_robot_port'),
            'robot_grip_type': LaunchConfiguration('left_robot_grip_type'),
            'test': 'false',
        }.items(),
    )
    right_driver_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([arm_pkg_path, robot_file])),
        launch_arguments={
            'robot_host': LaunchConfiguration('right_robot_host'),
            'robot_port': LaunchConfiguration('right_robot_port'),
            'robot_grip_type': LaunchConfiguration('right_robot_grip_type'),
            'test': 'false',
        }.items(),
    )
    left_impedance_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                arm_impedance_pkg_path,
                'arm_impedance.launch.py',
            ])),
        launch_arguments={
            'use_sim_time': 'false',
            'robot_type': LaunchConfiguration('robot_type'),
            'model_urdf': LaunchConfiguration('model_urdf'),
        }.items(),
    )
    right_impedance_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                arm_impedance_pkg_path,
                'arm_impedance.launch.py',
            ])),
        launch_arguments={
            'use_sim_time': 'false',
            'robot_type': LaunchConfiguration('robot_type'),
            'model_urdf': LaunchConfiguration('model_urdf'),
        }.items(),
    )

    chassis_group = GroupAction([
        PushRosNamespace('chassis'),
        chassis_driver_launch,
        chassis_impedance_launch,
    ])
    left_group = GroupAction([
        PushRosNamespace('left'),
        left_driver_launch,
        left_impedance_launch,
    ])
    right_group = GroupAction([
        PushRosNamespace('right'),
        right_driver_launch,
        right_impedance_launch,
    ])

    return LaunchDescription([
        chassis_host_arg,
        chassis_port_arg,
        robot_type_arg,
        model_urdf_arg,
        left_host_arg,
        left_port_arg,
        left_grip_arg,
        right_host_arg,
        right_port_arg,
        right_grip_arg,
        rviz_arg,
        use_cmd_arg,
        keyboard_launch,
        joystick_launch,
        chassis_group,
        left_group,
        right_group,
    ])
