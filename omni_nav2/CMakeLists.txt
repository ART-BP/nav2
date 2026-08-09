cmake_minimum_required(VERSION 3.8)
project(omni_nav2)

find_package(ament_cmake REQUIRED)

install(DIRECTORY launch maps params rviz
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
