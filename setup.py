from setuptools import setup, find_packages

setup(
    name='voiceextract',
    version='0.1.0',
    py_modules=['voiceextract', 'batch_spleeter', 'split_audio'],
    install_requires=[
        'pydub',
        'spleeter',
    ],
    entry_points={
        'console_scripts': [
            'voiceextract=voiceextract:main',
        ],
    },
    author='Your Name',
    description='A CLI tool to extract vocals and accompaniment from audio/video files.',
    classifiers=[
        'Programming Language :: Python :: 3',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
) 