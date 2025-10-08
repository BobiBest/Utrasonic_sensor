from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='hc_sr04_driver',
            executable='hc_sr04_node',
            name='hc_sr04',
            parameters=[{
                'trig_pin': 23,
                'echo_pin': 24,
                'rate_hz': 10.0,
                'min_range': 0.02,
                'max_range': 4.0,
                'field_of_view': 0.26
            }]
        )
    ])


