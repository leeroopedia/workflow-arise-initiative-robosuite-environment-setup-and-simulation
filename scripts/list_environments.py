#!/usr/bin/env python3
"""
List all available robosuite environments and robots.

Utility script for discovering what environments and robot models
are available in the installed robosuite version.

Usage:
    python scripts/list_environments.py
    python scripts/list_environments.py --robots-only
    python scripts/list_environments.py --envs-only
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.environment.selector import get_available_environments, get_available_robots


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--envs-only",
        action="store_true",
        help="Only list environments",
    )
    parser.add_argument(
        "--robots-only",
        action="store_true",
        help="Only list robots",
    )
    return parser.parse_args()


def main() -> None:
    """List available environments and robots."""
    args = parse_args()

    if not args.robots_only:
        envs = get_available_environments()
        print(f"\nAvailable Environments ({len(envs)}):")
        print("-" * 40)
        for env in envs:
            print(f"  {env}")

    if not args.envs_only:
        print(f"\nSingle-Arm Robots:")
        print("-" * 40)
        for robot in get_available_robots(exclude_bimanual=True):
            print(f"  {robot}")

        print(f"\nAll Robots (including bimanual):")
        print("-" * 40)
        for robot in get_available_robots():
            print(f"  {robot}")

    print()


if __name__ == "__main__":
    main()
