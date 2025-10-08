cmake_minimum_required(VERSION 3.8)
project(hc_sr04_sim)


find_package(ament_cmake REQUIRED)


install(DIRECTORY launch models urdf worlds rviz
DESTINATION share/${PROJECT_NAME}
)


ament_package()
