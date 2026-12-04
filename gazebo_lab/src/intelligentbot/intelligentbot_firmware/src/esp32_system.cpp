// ros2_control <-> ESP32. The controller calls write() and read() 100 times a second.
#include <fcntl.h>
#include <termios.h>
#include <unistd.h>

#include <cstdio>
#include <string>
#include <vector>

#include "hardware_interface/system_interface.hpp"
#include "hardware_interface/types/hardware_interface_type_values.hpp"
#include "pluginlib/class_list_macros.hpp"
#include "rclcpp/rclcpp.hpp"

namespace hw = hardware_interface;
using Return = hw::CallbackReturn;

namespace intelligentbot_firmware
{
class Esp32System : public hw::SystemInterface
{
  int port_ = -1;
  std::string buffer_;
  double command_[2] = {0, 0}, position_[2] = {0, 0}, velocity_[2] = {0, 0};   // left, right

public:
  // What ros2_control may read and set
  std::vector<hw::StateInterface> export_state_interfaces() override
  {
    std::vector<hw::StateInterface> list;
    for (size_t i = 0; i < 2; i++) {
      list.emplace_back(info_.joints[i].name, hw::HW_IF_POSITION, &position_[i]);
      list.emplace_back(info_.joints[i].name, hw::HW_IF_VELOCITY, &velocity_[i]);
    }
    return list;
  }

  std::vector<hw::CommandInterface> export_command_interfaces() override
  {
    std::vector<hw::CommandInterface> list;
    for (size_t i = 0; i < 2; i++) {
      list.emplace_back(info_.joints[i].name, hw::HW_IF_VELOCITY, &command_[i]);
    }
    return list;
  }

  // Open the USB port from the URDF
  Return on_activate(const rclcpp_lifecycle::State &) override
  {
    const auto name = info_.hardware_parameters["port"];
    port_ = open(name.c_str(), O_RDWR | O_NOCTTY | O_NONBLOCK);
    if (port_ < 0) {
      RCLCPP_FATAL(rclcpp::get_logger("Esp32System"), "Cannot open %s", name.c_str());
      return Return::ERROR;
    }
    termios t{};
    tcgetattr(port_, &t);
    cfmakeraw(&t);
    cfsetspeed(&t, B115200);
    tcsetattr(port_, TCSANOW, &t);
    return Return::SUCCESS;
  }

  Return on_deactivate(const rclcpp_lifecycle::State &) override
  {
    if (port_ >= 0) {
      dprintf(port_, "0 0\n");
      close(port_);
      port_ = -1;
    }
    return Return::SUCCESS;
  }

  // ESP32 -> ROS 2
  hw::return_type read(const rclcpp::Time &, const rclcpp::Duration &) override
  {
    char chunk[256];
    ssize_t n;
    while ((n = ::read(port_, chunk, sizeof(chunk))) > 0) {buffer_.append(chunk, n);}
    size_t end;
    while ((end = buffer_.find('\n')) != std::string::npos) {
      double p0, p1, v0, v1;
      if (sscanf(buffer_.c_str(), "%lf %lf %lf %lf", &p0, &p1, &v0, &v1) == 4) {
        position_[0] = p0; position_[1] = p1; velocity_[0] = v0; velocity_[1] = v1;
      }
      buffer_.erase(0, end + 1);
    }
    return hw::return_type::OK;
  }

  // ROS 2 -> ESP32
  hw::return_type write(const rclcpp::Time &, const rclcpp::Duration &) override
  {
    dprintf(port_, "%.2f %.2f\n", command_[0], command_[1]);
    return hw::return_type::OK;
  }
};
}  // namespace intelligentbot_firmware

PLUGINLIB_EXPORT_CLASS(intelligentbot_firmware::Esp32System, hardware_interface::SystemInterface)
