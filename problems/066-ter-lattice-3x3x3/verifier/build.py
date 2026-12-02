"""Build the portable-to-the-target-machine exhaustive DP executable."""
from pathlib import Path
import os
import subprocess


def main():
    root = Path(__file__).resolve().parent
    temp = root / 'build' / 'tmp'
    temp.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TEMP=str(temp), TMP=str(temp))
    subprocess.run([
        'clang++', '-std=c++17', '-O3', '-DNDEBUG',
        str(root / 'ter_dp.cpp'), '-o', str(root / 'ter_dp.exe'),
    ], cwd=root, env=env, check=True)


if __name__ == '__main__':
    main()
