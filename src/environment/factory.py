"""
Environment factory for creating configured robosuite environments.

Handles controller configuration loading and environment instantiation
through robosuite's make() factory function.
"""

import logging
from collections import OrderedDict
from typing import Any, Dict, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


def load_controller_config(
    controller: Optional[str] = None,
    robot: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """
    Load a composite controller configuration for the given robot.

    The controller configuration defines how the robot's actuators are
    organized (arm, gripper, base) and which low-level controllers
    (OSC_POSE, JOINT_POSITION, etc.) are used for each body part.

    Args:
        controller: Controller name (e.g., "BASIC", "WHOLE_BODY_IK") or
            path to a JSON config file. If None, loads the robot's default.
        robot: Robot name used to look up default controller config.
            Required if controller is None.

    Returns:
        Controller configuration dictionary, or None if loading fails.

    Raises:
        FileNotFoundError: If the controller config file is not found.
    """
    from robosuite.controllers.composite.composite_controller_factory import (
        load_composite_controller_config,
    )

    logger.info(
        "Loading controller config (controller=%s, robot=%s)",
        controller,
        robot,
    )
    config = load_composite_controller_config(controller=controller, robot=robot)
    logger.debug("Controller config loaded: type=%s", config.get("type") if config else None)
    return config


def create_environment(
    env_name: str,
    robots: str,
    controller_configs: Optional[Dict[str, Any]] = None,
    has_renderer: bool = True,
    has_offscreen_renderer: bool = False,
    use_camera_obs: bool = False,
    control_freq: int = 20,
    horizon: int = 1000,
    ignore_done: bool = True,
    reward_shaping: bool = False,
    **kwargs: Any,
) -> Any:
    """
    Create a robosuite manipulation environment.

    Instantiates the environment using robosuite.make(), which triggers the
    full scene assembly pipeline: Arena creation, Robot loading with gripper,
    Object placement, and MJCF model merging into a unified MuJoCo simulation.

    Args:
        env_name: Registered environment name (e.g., "Lift", "Stack", "Door").
        robots: Robot model name (e.g., "Panda", "Sawyer", "UR5e").
        controller_configs: Controller configuration dict from
            load_controller_config(). If None, uses robot's default.
        has_renderer: Enable on-screen OpenGL rendering.
        has_offscreen_renderer: Enable off-screen rendering for pixel obs.
        use_camera_obs: Include camera images in observations.
        control_freq: Control frequency in Hz.
        horizon: Maximum episode length in timesteps.
        ignore_done: If True, env does not auto-reset on done.
        reward_shaping: Enable dense reward shaping.
        **kwargs: Additional keyword arguments passed to robosuite.make().

    Returns:
        Instantiated robosuite MujocoEnv (or subclass).

    Raises:
        Exception: If env_name is not a registered environment.
    """
    import robosuite

    make_kwargs: Dict[str, Any] = {
        "env_name": env_name,
        "robots": robots,
        "has_renderer": has_renderer,
        "has_offscreen_renderer": has_offscreen_renderer,
        "use_camera_obs": use_camera_obs,
        "control_freq": control_freq,
        "horizon": horizon,
        "ignore_done": ignore_done,
        "reward_shaping": reward_shaping,
    }

    if controller_configs is not None:
        make_kwargs["controller_configs"] = controller_configs

    make_kwargs.update(kwargs)

    logger.info(
        "Creating environment: %s with robot %s (control_freq=%d, horizon=%d)",
        env_name,
        robots,
        control_freq,
        horizon,
    )
    env = robosuite.make(**make_kwargs)
    logger.info("Environment created successfully")
    return env


def get_action_bounds(env: Any) -> Tuple[np.ndarray, np.ndarray]:
    """
    Retrieve the action space bounds from the environment.

    Args:
        env: A robosuite environment instance.

    Returns:
        Tuple of (low, high) numpy arrays defining action bounds.
    """
    low, high = env.action_spec
    logger.debug("Action space: dim=%d, low=%s, high=%s", low.shape[0], low, high)
    return low, high
