from setuptools import setup

name = 'turtle_lab'
nodes = ['number_publisher', 'number_subscriber', 'circle', 'polygon', 'spawner', 'area_server', 'area_client']

setup(
    name=name, version='1.0.0', packages=[name],
    data_files=[('share/ament_index/resource_index/packages', ['resource/' + name]),
                ('share/' + name, ['package.xml'])],
    install_requires=['setuptools'], license='MIT',
    entry_points={'console_scripts': [f'{n} = {name}.{n}:main' for n in nodes]},
)
