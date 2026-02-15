#!/usr/bin/env python3
"""
Inspect a robosuite environment without running a full simulation.

Creates the environment, performs a single reset, inspects the observation
space and action space, and then closes. Useful for understanding the
interface before running a full simulation or training loop.

Usage:
    python scripts/inspect_env.py --env-name Lift --robots Panda
    python scripts/inspect_env.py --env-name Stack --robots Sawyer
    python scripts/inspect_env.py --env-name Door --robots UR5e
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from src.environment.factory import create_environment, get_action_bounds
from src.simulation.observer import inspect_observations, get_observation_dim

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--env-name",
        type=str,
        default="Lift",
        help="Environment name (default: Lift)",
    )
    parser.add_argument(
        "--robots",
        type=str,
        default="Panda",
        help="Robot model name (default: Panda)",
    )
    return parser.parse_args()


def main() -> None:
    """Inspect an environment's observation and action spaces."""
    args = parse_args()

    logger.info("Creating environment: %s with robot %s", args.env_name, args.robots)

    env = create_environment(
        env_name=args.env_name,
        robots=args.robots,
        has_renderer=False,
        has_offscreen_renderer=False,
        use_camera_obs=False,
    )

    try:
        # Reset and get initial observations
        obs = env.reset()

        # Action space info
        low, high = get_action_bounds(env)
        print("\n" + "=" * 60)
        print("ACTION SPACE")
        print("=" * 60)
        print(f"  Dimension: {low.shape[0]}")
        print(f"  Low:  {low}")
        print(f"  High: {high}")

        # Observation space info
        inspect_observations(obs)

        # Total observation dimension
        total_dim = get_observation_dim(obs)
        print(f"Total 1-D observation dimension: {total_dim}")

        # Run a single step to verify the loop works
        action = np.zeros(low.shape[0])
        obs, reward, done, info = env.step(action)
        print(f"\nSingle step test: reward={reward:.4f}, done={done}")
        print(f"Info keys: {list(info.keys()) if info else 'none'}")

    finally:
        env.close()
        logger.info("Environment closed.")


if __name__ == "__main__":
    main()
