"""
Environment and robot selection utilities.

Provides both interactive (CLI) and programmatic methods for selecting
robosuite environments and robot models.
"""

import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

# Available single-arm robots in robosuite
SINGLE_ARM_ROBOTS = [
    "Panda",
    "Sawyer",
    "UR5e",
    "IIWA",
    "Jaco",
    "Kinova3",
    "XArm7",
]

# Bimanual/multi-arm robots
BIMANUAL_ROBOTS = [
    "Baxter",
    "GR1ArmsOnly",
    "Tiago",
]


def get_available_environments() -> List[str]:
    """
    Retrieve all registered robosuite environments.

    Returns:
        List of environment name strings sorted alphabetically.

    Raises:
        ImportError: If robosuite is not installed.
    """
    import robosuite

    envs = sorted(robosuite.ALL_ENVIRONMENTS)
    logger.debug("Found %d registered environments", len(envs))
    return envs


def get_available_robots(
    exclude_bimanual: bool = False,
    use_humanoids: bool = False,
    exclude_single_arm: bool = False,
) -> List[str]:
    """
    Retrieve available robot models based on filter criteria.

    Args:
        exclude_bimanual: If True, excludes bimanual robots (Baxter, etc.).
        use_humanoids: If True, includes humanoid robots (GR1).
        exclude_single_arm: If True, excludes single-arm robots.

    Returns:
        Sorted list of robot name strings.
    """
    robots = set()

    if not exclude_single_arm:
        robots.update(SINGLE_ARM_ROBOTS)

    if not exclude_bimanual:
        robots.update(BIMANUAL_ROBOTS)

    if use_humanoids:
        robots.add("GR1ArmsOnly")

    return sorted(robots)


def select_environment(env_name: Optional[str] = None) -> str:
    """
    Select a robosuite environment by name or via interactive CLI prompt.

    Args:
        env_name: Environment name. If None, presents an interactive menu.

    Returns:
        Selected environment name string.

    Raises:
        ValueError: If env_name is not in the registered environments.
    """
    envs = get_available_environments()

    if env_name is not None:
        if env_name not in envs:
            raise ValueError(
                f"Environment '{env_name}' not found. "
                f"Available environments: {', '.join(envs)}"
            )
        logger.info("Selected environment: %s", env_name)
        return env_name

    # Interactive selection
    print("\nAvailable environments:\n")
    for i, env in enumerate(envs):
        print(f"  [{i}] {env}")
    print()

    try:
        idx = int(input(f"Choose an environment (0-{len(envs) - 1}): "))
        idx = max(0, min(idx, len(envs) - 1))
    except (ValueError, EOFError):
        idx = 0
        print(f"Invalid input. Using default: {envs[idx]}")

    logger.info("Selected environment: %s", envs[idx])
    return envs[idx]


def select_robot(
    robot_name: Optional[str] = None,
    exclude_bimanual: bool = False,
    use_humanoids: bool = False,
    exclude_single_arm: bool = False,
) -> str:
    """
    Select a robot model by name or via interactive CLI prompt.

    Args:
        robot_name: Robot name. If None, presents an interactive menu.
        exclude_bimanual: If True, excludes bimanual robots.
        use_humanoids: If True, includes humanoid robots.
        exclude_single_arm: If True, excludes single-arm robots.

    Returns:
        Selected robot name string.

    Raises:
        ValueError: If robot_name is not in the available robots.
    """
    robots = get_available_robots(
        exclude_bimanual=exclude_bimanual,
        use_humanoids=use_humanoids,
        exclude_single_arm=exclude_single_arm,
    )

    if robot_name is not None:
        if robot_name not in robots:
            raise ValueError(
                f"Robot '{robot_name}' not found. "
                f"Available robots: {', '.join(robots)}"
            )
        logger.info("Selected robot: %s", robot_name)
        return robot_name

    # Interactive selection
    print("\nAvailable robots:\n")
    for i, robot in enumerate(robots):
        print(f"  [{i}] {robot}")
    print()

    try:
        idx = int(input(f"Choose a robot (0-{len(robots) - 1}): "))
        idx = max(0, min(idx, len(robots) - 1))
    except (ValueError, EOFError):
        idx = 0
        print(f"Invalid input. Using default: {robots[idx]}")

    logger.info("Selected robot: %s", robots[idx])
    return robots[idx]
