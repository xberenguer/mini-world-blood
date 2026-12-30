"""Build or verify a private LAM8 file using only existing local inputs."""
import argparse
from pathlib import Path

from .pack import build, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene', type=Path, help='directory with matching LAG1 and LAV1')
    parser.add_argument('file', type=Path, help='path to la-materials.bin')
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--check', action='store_true', help='verify an existing file')
    choice.add_argument('--build', type=Path, metavar='INPUTS', help='directory containing samples/')
    args = parser.parse_args()
    if args.check:
        verify(args.file, args.scene)
    else:
        build(args.file, args.scene, args.build)


if __name__ == '__main__':
    main()
