from setuptools import setup

name = 'intelligentbot_scripts'
nodes = ['read_lidar', 'read_imu', 'read_camera', 'detect_qr', 'maze_solver',
         'obstacle_avoidance', 'wall_follower', 'polygon', 'patrol']

setup(
    name=name, version='1.0.0', packages=[name],
    data_files=[('share/ament_index/resource_index/packages', ['resource/' + name]),
                ('share/' + name, ['package.xml'])],
    install_requires=['setuptools'], license='MIT',
    entry_points={'console_scripts': [f'{n} = {name}.{n}:main' for n in nodes]},
)
