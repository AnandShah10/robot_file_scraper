from setuptools import setup, find_packages

setup(
    name="robotxplorer",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "requests",
        "termcolor",
        "tqdm",
        "beautifulsoup4",
        "flask"
    ],
    entry_points={
        "console_scripts": [
            "robotxplorer=robotXplorer:main",
        ],
    },
    include_package_data=True,
    description="Automated robots.txt recon tool with CLI + Web UI",
    author="Your Name",
    author_email="your@email.com",
    url="https://github.com/yourusername/robotxplorer",
    classifiers=[
        "Programming Language :: Python :: 3",
    ],
)
