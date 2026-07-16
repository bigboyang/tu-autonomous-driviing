import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'firebot_perception'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='fe',
    maintainer_email='bigboyang@knou.ac.kr',
    description='인지 통합: YOLO 객체탐지 + 열화상 발열탐지 + 센서융합(요구조자 확정)',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'yolo_node = firebot_perception.yolo_node:main',
            'thermal_node = firebot_perception.thermal_node:main',
            'fusion_node = firebot_perception.fusion_node:main',
        ],
    },
)
