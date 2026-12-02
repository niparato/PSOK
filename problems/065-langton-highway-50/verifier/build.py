"""Build the portable exhaustive search executable (no runtime compilation)."""
import os
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent
os.chdir(root)
subprocess.run([
    'clang++', '-O3', '-std=c++17', '-DNDEBUG', '-static',
    str(root / 'search.cpp'), '-o', str(root / 'search.exe'),
], check=True)
print('Built search.exe')
