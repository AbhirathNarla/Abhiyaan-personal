from setuptools import find_packages, setup

package_name = 'h_pkg'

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
    maintainer_email='abhirath@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'publisher = h_pkg.publisher:main',
            'subscriber = h_pkg.subscriber:main',
            'pingpong = h_pkg.pingpong:main',
            'pingpongv2 = h_pkg.pingpongv2:main',
        ],
    },
)
