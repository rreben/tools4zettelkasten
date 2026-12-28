# test_packaging.py
"""Tests that a fresh installation contains everything the tools need."""
import ast
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tools4zettelkasten import flask_views

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / 'tools4zettelkasten'

# Import names that differ from the name of the distribution.
DISTRIBUTIONS = {
    'dotenv': 'python-dotenv',
    'markdown_it': 'markdown-it-py',
    'pymdownx': 'pymdown-extensions',
}
# Modules that need an optional extra and are only imported on demand.
OPTIONAL_MODULES = {'mcp_server.py', 'rag.py'}


def normalize(requirement):
    name = re.match(r'[A-Za-z0-9._-]+', requirement).group(0)
    return re.sub(r'[-_.]+', '-', name).lower()


def setup_requirements():
    tree = ast.parse((ROOT / 'setup.py').read_text(encoding='utf-8'))
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg == 'install_requires':
            return {normalize(r) for r in ast.literal_eval(node.value)}
    raise AssertionError('install_requires not found in setup.py')


def file_requirements():
    lines = (ROOT / 'requirements.txt').read_text(
        encoding='utf-8').splitlines()
    return {normalize(line) for line in lines
            if line.strip() and not line.startswith('#')}


def used_distributions():
    """Distributions imported at module level or as markdown extension."""
    modules = {extension.split('.')[0]
               for extension in flask_views.MARKDOWN_EXTENSIONS
               if '.' in extension}
    for source in PACKAGE.glob('*.py'):
        if source.name in OPTIONAL_MODULES:
            continue
        for node in ast.parse(source.read_text(encoding='utf-8')).body:
            if isinstance(node, ast.Import):
                modules |= {a.name.split('.')[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                modules.add(node.module.split('.')[0])
    if hasattr(sys, 'stdlib_module_names'):
        modules -= sys.stdlib_module_names
    else:
        pytest.skip('sys.stdlib_module_names needs Python 3.10')
    modules.discard('tools4zettelkasten')
    return {normalize(DISTRIBUTIONS.get(m, m)) for m in modules}


def test_used_distributions_are_declared():
    assert used_distributions() - setup_requirements() == set()


def test_requirements_txt_matches_setup():
    assert file_requirements() == setup_requirements()


def test_built_package_contains_data_files(tmp_path):
    pytest.importorskip('setuptools')
    source = tmp_path / 'source'
    source.mkdir()
    for name in ('setup.py', 'setup.cfg', 'pyproject.toml', 'MANIFEST.in',
                 'README.rst', 'LICENSE.txt'):
        shutil.copy(ROOT / name, source)
    for package in (PACKAGE, ROOT / 'tests'):
        shutil.copytree(
            package, source / package.name,
            ignore=shutil.ignore_patterns('__pycache__', '.DS_Store'))
    build_lib = tmp_path / 'lib'
    subprocess.run(
        [sys.executable, 'setup.py', 'build_py', '--build-lib',
         str(build_lib)],
        cwd=source, check=True, capture_output=True, timeout=120)

    expected = {p.relative_to(source) for p in
                (source / PACKAGE.name).rglob('*') if p.is_file()}
    built = {p.relative_to(build_lib) for p in build_lib.rglob('*')
             if p.is_file()}
    # Neither missing files nor additional packages such as tests/.
    assert built == expected


def read_setting(package_parent, cwd):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith('ZETTELKASTEN')}
    env['PYTHONPATH'] = str(package_parent)
    # With "python -c", dotenv always searches the working directory. A script
    # behaves like the installed command.
    script = package_parent / 'read_setting.py'
    script.write_text('from tools4zettelkasten import settings\n'
                      'print(settings.ZETTELKASTEN)\n')
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=cwd, env=env, check=True, capture_output=True, text=True,
        timeout=60)
    return result.stdout.strip()


@pytest.fixture
def installed_package(tmp_path):
    """A copy of the package outside of the repository."""
    site = tmp_path / 'site'
    shutil.copytree(PACKAGE, site / PACKAGE.name)
    workdir = tmp_path / 'work'
    workdir.mkdir()
    (workdir / '.env').write_text('ZETTELKASTEN=from_workdir\n')
    return site, workdir


def test_env_file_is_found_from_working_directory(installed_package):
    site, workdir = installed_package
    assert read_setting(site, workdir) == 'from_workdir'


def test_env_file_next_to_package_has_priority(installed_package):
    site, workdir = installed_package
    (site / '.env').write_text('ZETTELKASTEN=from_project\n')
    assert read_setting(site, workdir) == 'from_project'
