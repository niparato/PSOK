"""Build the optional portable exact-arithmetic accelerator."""
from pathlib import Path
import os
import subprocess

root = Path(__file__).resolve().parent
subprocess.run(['clang++', '-O2', '-std=c++17', str(root / 'linear.cpp'),
                '-o', str(root / 'linear.exe')], check=True, cwd=root,
               env={**os.environ, 'TMP': str(root), 'TEMP': str(root)})
