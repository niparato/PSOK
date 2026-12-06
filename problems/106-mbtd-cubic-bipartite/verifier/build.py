import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent
build = root / 'build'
build.mkdir(exist_ok=True)
compiler = 'clang++' if sys.platform == 'win32' else 'g++'
exe = build / ('mbtd.exe' if sys.platform == 'win32' else 'mbtd')
subprocess.run([compiler, '-std=c++17', '-O3', '-DNDEBUG', str(root / 'mbtd.cpp'), '-o', str(exe)], check=True)
