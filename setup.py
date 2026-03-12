"""Setup configuration for cli-anything-imagemagick."""

from setuptools import setup, find_namespace_packages

setup(
    name="cli-anything-imagemagick",
    version="0.1.0",
    author="OpenClaw Agent",
    description="OpenClaw Agent Harness for ImageMagick CLI tool",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    packages=find_namespace_packages(include=["cli_anything*"]),
    install_requires=[
        "click>=8.0.0",
        "prompt-toolkit>=3.0.0",
        "rich>=12.0.0",
    ],
    entry_points={
        "console_scripts": [
            "cli-anything-imagemagick=cli_anything.imagemagick.imagemagick_cli:main",
        ],
    },
    python_requires=">=3.9",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)