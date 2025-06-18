# setup.py
from setuptools import setup, find_packages

setup(
    name="text_analysis_tool",
    version="0.1",
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'text-analysis-tool=text_analysis_tool.main:main',
        ],
    },
)