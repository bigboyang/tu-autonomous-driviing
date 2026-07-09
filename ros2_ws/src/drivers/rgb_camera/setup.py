from setuptools import find_packages, setup

package_name = 'rgb_camera'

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
    description='일반(RGB) 카메라 드라이버 노드 (장애물 탐지용 컬러 이미지 토픽 발행)',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'rgb_camera_node = rgb_camera.rgb_camera_node:main'
        ],
    },
)
