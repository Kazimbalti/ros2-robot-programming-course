cmake_minimum_required(VERSION 3.8)
project(my_robot)
find_package(ament_cmake REQUIRED)
install(DIRECTORY cad config launch maps meshes models rviz urdf worlds
  DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/maze_solver.py DESTINATION lib/${PROJECT_NAME})
ament_package()
