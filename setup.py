from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="poetsteg",
    version="1.0.0",
    author="PoetSteg Contributors",
    description="将秘密信息隐藏在可运行的代码诗歌中 - Code Poetry Steganography",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/PoetSteg",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Security :: Cryptography",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    keywords="steganography, poetry, code, hiding, secret, art",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/PoetSteg/issues",
        "Source": "https://github.com/yourusername/PoetSteg",
    },
)
