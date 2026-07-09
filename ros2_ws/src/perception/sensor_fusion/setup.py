from setuptools import find_packages, setup

package_name = 'sensor_fusion'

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
    maintainer='fe',
    maintainer_email='bigboyang@knou.ac.kr',
    description='RGB 사람탐지 + 열화상 발열 + 라이다 거리를 융합해 요구조자를 확정하는 노드',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'sensor_fusion_node = sensor_fusion.sensor_fusion_node:main'
        ],
    },
)
