# Robot gallery

Krytn, Scorpion, Haul Truck and KUKA KR6 for Gazebo Sim (Fortress) and ROS 2 Humble.

Adapted from John Vial's "Start Creating Robots" course,
https://github.com/johnny555/start-creating-robots-email (Apache-2.0; Krytn and cafe package BSD-2-Clause).
Inertia macros: Osnabrueck University (BSD, see `robots/common/inertial.xacro`).

Changes: one package and one launch file; model paths no longer hard-coded; Krytn wheel
radius and separation corrected; Scorpion drive and tail control added; Haul Truck rebuilt
with Ackermann steering; the KR6 pick-and-place uses a ROS 2 action instead of pymoveit2.
