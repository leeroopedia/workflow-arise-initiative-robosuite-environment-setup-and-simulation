#!/usr/bin/env python3
"""
Run a robosuite environment simulation.

This is the main entry point for the Environment Setup and Simulation
workflow. It creates a robosuite manipulation environment, resets it,
and runs an action-observation loop with configurable parameters.

Usage:
    python scripts/run_simulation.py
    python scripts/run_simulation.py --config config/default.yaml
    python scripts/run_simulation.py --env-name Lift --robots Panda --num-steps 5000
    python scripts/run_simulation.py --env-name Stack --robots Sawyer --action-mode zero --no-render
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.environment.factory import create_environment, load_controller_config
from src.environment.selector import select_environment, select_robot
from src.simulation.loop import run_simulation
from src.simulation.observer import inspect_observations
from src.utils.config import load_config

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

    # Configuration
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to YAML configuration file (default: use built-in defaults)",
    )

    # Environment overrides
    parser.add_argument(
        "--env-name",
        type=str,
        default=None,
        help="Environment name (e.g., Lift, Stack, Door). Overrides config file.",
    )
    parser.add_argument(
        "--robots",
        type=str,
        default=None,
        help="Robot model name (e.g., Panda, Sawyer, UR5e). Overrides config file.",
    )
    parser.add_argument(
        "--controller",
        type=str,
        default=None,
        help="Controller type (e.g., BASIC, WHOLE_BODY_IK). Overrides config file.",
    )

    # Rendering overrides
    parser.add_argument(
        "--no-render",
        action="store_true",
        help="Disable on-screen rendering (headless mode)",
    )

    # Simulation overrides
    parser.add_argument(
        "--num-steps",
        type=int,
        default=None,
        help="Number of simulation steps to run. Overrides config file.",
    )
    parser.add_argument(
        "--num-episodes",
        type=int,
        default=None,
        help="Number of episodes to run (0 = continuous). Overrides config file.",
    )
    parser.add_argument(
        "--action-mode",
        type=str,
        choices=["random", "zero"],
        default=None,
        help="Action sampling mode. Overrides config file.",
    )
    parser.add_argument(
        "--control-freq",
        type=int,
        default=None,
        help="Control frequency in Hz. Overrides config file.",
    )
    parser.add_argument(
        "--max-frame-rate",
        type=int,
        default=None,
        help="Max rendering frame rate in Hz. Overrides config file.",
    )

    # Interaction mode
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Use interactive CLI prompts for environment and robot selection",
    )

    return parser.parse_args()


def main() -> None:
    """Run the environment setup and simulation workflow."""
    args = parse_args()

    # Step 0: Load configuration
    config = load_config(args.config)

    # Apply CLI overrides
    if args.env_name is not None:
        config["environment"]["name"] = args.env_name
    if args.robots is not None:
        config["environment"]["robots"] = args.robots
    if args.controller is not None:
        config["environment"]["controller"] = args.controller
    if args.no_render:
        config["rendering"]["has_renderer"] = False
    if args.num_steps is not None:
        config["loop"]["num_steps"] = args.num_steps
    if args.num_episodes is not None:
        config["loop"]["num_episodes"] = args.num_episodes
    if args.action_mode is not None:
        config["loop"]["action_mode"] = args.action_mode
    if args.control_freq is not None:
        config["simulation"]["control_freq"] = args.control_freq
    if args.max_frame_rate is not None:
        config["loop"]["max_frame_rate"] = args.max_frame_rate

    # Step 1: Select environment and robot
    logger.info("=" * 60)
    logger.info("Step 1: Select Environment and Robot")
    logger.info("=" * 60)

    if args.interactive:
        env_name = select_environment()
        robot_name = select_robot()
    else:
        env_name = config["environment"]["name"]
        robot_name = config["environment"]["robots"]
        logger.info("Environment: %s | Robot: %s", env_name, robot_name)

    # Step 2: Configure controller
    logger.info("=" * 60)
    logger.info("Step 2: Configure Controller")
    logger.info("=" * 60)

    controller_type = config["environment"]["controller"]
    controller_configs = None
    if controller_type is not None:
        controller_configs = load_controller_config(
            controller=controller_type,
            robot=robot_name,
        )
    else:
        logger.info("Using robot's default controller")

    # Step 3: Create environment
    logger.info("=" * 60)
    logger.info("Step 3: Create Environment")
    logger.info("=" * 60)

    env = create_environment(
        env_name=env_name,
        robots=robot_name,
        controller_configs=controller_configs,
        has_renderer=config["rendering"]["has_renderer"],
        has_offscreen_renderer=config["rendering"]["has_offscreen_renderer"],
        use_camera_obs=config["rendering"]["use_camera_obs"],
        control_freq=config["simulation"]["control_freq"],
        horizon=config["simulation"]["horizon"],
        ignore_done=config["simulation"]["ignore_done"],
        reward_shaping=config["simulation"]["reward_shaping"],
    )

    # Step 4: Reset and run simulation loop
    logger.info("=" * 60)
    logger.info("Step 4: Reset and Run Simulation Loop")
    logger.info("=" * 60)

    try:
        stats = run_simulation(
            env=env,
            num_steps=config["loop"]["num_steps"],
            max_frame_rate=config["loop"]["max_frame_rate"],
            action_mode=config["loop"]["action_mode"],
            num_episodes=config["loop"]["num_episodes"],
            camera_id=config["rendering"]["camera_id"],
            render=config["rendering"]["has_renderer"],
        )

        # Step 5: Inspect observations and close
        logger.info("=" * 60)
        logger.info("Step 5: Inspect Observations and Close")
        logger.info("=" * 60)

        if stats["final_obs"] is not None:
            inspect_observations(stats["final_obs"])

        logger.info("Simulation Statistics:")
        logger.info("  Total steps:    %d", stats["total_steps"])
        logger.info("  Total episodes: %d", stats["total_episodes"])
        logger.info("  Total reward:   %.4f", stats["total_reward"])
        if stats["episode_rewards"]:
            import numpy as np
            rewards = stats["episode_rewards"]
            logger.info("  Avg episode reward: %.4f", np.mean(rewards))

    finally:
        logger.info("Closing environment...")
        env.close()
        logger.info("Done.")


if __name__ == "__main__":
    main()
