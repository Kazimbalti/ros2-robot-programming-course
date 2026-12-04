cmake_minimum_required(VERSION 3.8)
project(intelligentbot_firmware)
find_package(ament_cmake REQUIRED)
find_package(hardware_interface REQUIRED)
find_package(pluginlib REQUIRED)
find_package(rclcpp REQUIRED)

add_library(${PROJECT_NAME} SHARED src/esp32_system.cpp)
ament_target_dependencies(${PROJECT_NAME} hardware_interface pluginlib rclcpp)
pluginlib_export_plugin_description_file(hardware_interface plugin.xml)

install(TARGETS ${PROJECT_NAME} DESTINATION lib)
install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/fake_esp32.py scripts/imu_driver.py scripts/ultrasonic_driver.py scripts/lcd_driver.py
  DESTINATION lib/${PROJECT_NAME})
ament_package()
