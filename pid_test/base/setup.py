from setuptools import find_packages, setup

package_name = 'base'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='abhirath',
    maintainer_email='abhirathnarla2007@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
        'encoder = base.encoder_node:main',
        'monitor = base.monitor:main',
        'pid = base.pid:main',
        'joystick = base.joystick:main',
        'mc = base.motor_controller:main'
        ],
    },
)
