from setuptools import find_packages, setup

package_name = 'practice_pkg'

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
    maintainer='sk',
    maintainer_email='sk@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            "test_node = practice_pkg.test:main",
            'move_publisher_node=practice_pkg.move_publisher:main'
            'turtle_pose_subscriber_node=practice_pkg.turtle_pose_subscriber:main'
            'continuous_finder.py_node=pract_pkg_continuous_finder.py:main'
        ],
    },
)
