from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    pkg_path = get_package_share_directory('hc_sr04_sim')
    world_path = os.path.join(pkg_path, 'worlds', 'ultrasonic_world.sdf')


    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py'
    )),
    launch_arguments={'world': world_path}.items()
)


    return LaunchDescription([gazebo_launch])
