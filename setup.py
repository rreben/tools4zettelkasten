# setup.py
# Copyright (c) 2022 Dr. Rupert Rebentisch
# Licensed under the MIT license


from setuptools import setup, find_packages

with open("README.rst", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name='tools4zettelkasten',
    packages=find_packages(include=['tools4zettelkasten*']),
    description=(
        'This project provides tools to setup' +
        'a Zettelkasten System based on simple interlinked markdown files'),
    long_description=long_description,
    long_description_content_type='text/x-rst',
    author='Dr. Rupert Rebentisch',
    author_email='rupert.rebentisch@gmail.com',
    install_requires=[
        'Click',
        'colorama',
        'Flask',
        'Flask-PageDown',
        'Flask-WTF',
        'graphviz',
        'importlib-metadata',
        'inquirerpy',
        'itsdangerous',
        'Jinja2',
        'Markdown',
        'markdown-it-py>=3,<5',
        'MarkupSafe',
        'pfzy',
        'prompt-toolkit',
        'pyfiglet',
        'python-dotenv',
        'Pygments',
        'pymdown-extensions>=10.0',
        'wcwidth',
        'Werkzeug',
        'WTForms',
        'zipp'
    ],
    extras_require={
        'mcp': ['mcp[cli]>=1.28,<2'],
        'rag': [
            'chromadb>=0.4.0',
            'sentence-transformers>=2.2.0',
            'openai>=1.0.0',
        ],
    },
    # The data files (VERSION, templates, static files) are listed in
    # MANIFEST.in.
    include_package_data=True,
    entry_points={
        'console_scripts': [
            'tools4zettelkasten = tools4zettelkasten:ZettelkastenTools.run'
        ],
    },
)
