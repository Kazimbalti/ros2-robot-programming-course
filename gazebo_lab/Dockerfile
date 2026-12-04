# ROS 2 Humble + Gazebo Sim (Fortress) + FreeCAD + Blender, for Lectures 7 and 8 and AMR-Mastery.
# Built on the same browser-desktop image as docker.html.
FROM thinkautonomous/ros2-humble-ubuntu-desktop-vnc:latest

# Retry slow downloads instead of hanging
RUN printf 'Acquire::Retries "8";\nAcquire::http::Timeout "20";\nAcquire::https::Timeout "20";\nAcquire::http::Pipeline-Depth "0";\n' > /etc/apt/apt.conf.d/80-retries

# The ROS signing key inside the base image has expired. Replace it with the
# official ros2-apt-source package, which keeps the key up to date.
ARG ROS_APT_SOURCE_VERSION=1.3.0
RUN rm -f /etc/apt/sources.list.d/ros2.list /usr/share/keyrings/ros-archive-keyring.gpg \
 && curl -fsSL --retry 5 -o /tmp/ros2-apt-source.deb \
    "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.jammy_all.deb" \
 && dpkg -i /tmp/ros2-apt-source.deb \
 && rm /tmp/ros2-apt-source.deb

# Keep all ROS packages at matching versions before adding new ones
RUN apt-get update \
 && apt-get install -y --only-upgrade $(dpkg-query -W -f='${Package} ' 'ros-humble-*')

RUN apt-get install -y --no-install-recommends \
      ros-humble-ros-gz ros-humble-ign-ros2-control \
      ros-humble-ros2-control ros-humble-ros2-controllers \
      ros-humble-xacro ros-humble-joint-state-publisher-gui \
      ros-humble-rqt-robot-steering ros-humble-teleop-twist-keyboard

RUN apt-get install -y --no-install-recommends \
      ros-humble-moveit ros-humble-slam-toolbox ros-humble-navigation2 ros-humble-nav2-bringup

RUN apt-get install -y --no-install-recommends freecad blender

# AMR-Mastery (IntelligentBot)
RUN apt-get update && apt-get install -y --no-install-recommends \
      ros-humble-twist-mux ros-humble-joy ros-humble-teleop-twist-joy ros-humble-turtlesim \
      ros-humble-rplidar-ros ros-humble-v4l2-camera ros-humble-cv-bridge \
      python3-pyzbar python3-smbus qrencode

# Every new terminal is ready to use
RUN printf '\nsource /opt/ros/humble/setup.bash\n[ -f /gazebo_ws/install/setup.bash ] && source /gazebo_ws/install/setup.bash\n[ -e ~/rover_ws ] || ln -s /gazebo_ws ~/rover_ws\n' >> /etc/bash.bashrc
# No screensaver (it would lock the desktop)
RUN rm -f /usr/bin/mate-screensaver

# The desktop user must be able to build here
RUN mkdir -p /gazebo_ws && chmod 777 /gazebo_ws
WORKDIR /gazebo_ws
