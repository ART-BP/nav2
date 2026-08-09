cmake_minimum_required(VERSION 3.8)
project(omni_gazebo)

find_package(ament_cmake REQUIRED)

install(DIRECTORY config launch meshes urdf world
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS scripts/cmd_vel_timeout.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
