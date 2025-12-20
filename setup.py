"""Setup script for CORD"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
if readme_path.exists():
    with open(readme_path, 'r', encoding='utf-8') as f:
        long_description = f.read()
else:
    long_description = "CORD - Coordination of Resilient Decentralized Intelligence"

setup(
    name='cord-lang',
    version='0.1.0',
    description='A Domain-Specific Language for Multi-Agent AI Coordination',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='CORD Team',
    author_email='cord@example.com',
    url='https://github.com/yourusername/cord-project',
    packages=find_packages(),
    include_package_data=True,
    package_data={
        'cord.compiler': ['*.lark'],
    },
    install_requires=[
        'lark>=1.1.0',
        'pydantic>=2.0.0',
        'aiohttp>=3.8.0',
    ],
    extras_require={
        'dev': [
            'pytest>=7.0.0',
            'pytest-asyncio>=0.21.0',
            'black>=23.0.0',
            'mypy>=1.0.0',
        ],
        'temporal': [
            'temporalio>=1.0.0',
        ],
        'llm': [
            'openai>=1.0.0',
            'anthropic>=0.3.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'cord=cord.cli.main:main',
        ],
    },
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Compilers',
        'Topic :: Scientific/Engineering :: Artificial Intelligence',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
    python_requires='>=3.9',
    keywords='ai agents multi-agent coordination dsl compiler',
)
