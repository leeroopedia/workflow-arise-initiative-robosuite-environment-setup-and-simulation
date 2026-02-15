"""
Simulation loop for running robosuite environments.

Provides the core reset-step-render loop with support for random or
zero-action policies, frame rate limiting, and multi-episode execution.
"""

import logging
import time
from collections import OrderedDict
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


def sample_action(env: Any, mode: str = "random") -> np.ndarray:
    """
    Sample an action for the environment.

    Args:
        env: A robosuite environment instance.
        mode: Action sampling mode.
            - "random": Sample from standard normal, shaped to action spec.
            - "zero": Return a zero action vector.

    Returns:
        Action numpy array matching the environment's action dimensions.

    Raises:
        ValueError: If mode is not recognized.
    """
    low, high = env.action_spec
    action_dim = low.shape[0]

    if mode == "random":
        return np.random.randn(action_dim)
    elif mode == "zero":
        return np.zeros(action_dim)
    else:
        raise ValueError(f"Unknown action mode: '{mode}'. Use 'random' or 'zero'.")


def run_simulation(
    env: Any,
    num_steps: int = 10000,
    max_frame_rate: int = 25,
    action_mode: str = "random",
    num_episodes: int = 0,
    camera_id: int = 0,
    render: bool = True,
) -> Dict[str, Any]:
    """
    Run the main simulation loop.

    Resets the environment, then repeatedly samples actions, steps the
    simulation, and optionally renders each frame. Collects summary
    statistics over the run.

    Args:
        env: A robosuite environment instance (from create_environment).
        num_steps: Total number of simulation steps to execute.
        max_frame_rate: Maximum rendering frame rate in Hz. Set to 0 to
            disable frame rate limiting.
        action_mode: How to generate actions ("random" or "zero").
        num_episodes: Number of episodes to run. If 0, runs continuously
            for num_steps total (resetting only when done=True).
        camera_id: Camera ID for the viewer.
        render: Whether to render each frame.

    Returns:
        Dictionary of simulation statistics:
            - total_steps: Number of steps executed
            - total_episodes: Number of episodes completed
            - total_reward: Cumulative reward across all steps
            - episode_rewards: List of per-episode cumulative rewards
            - final_obs: Last observation dictionary
    """
    logger.info(
        "Starting simulation: num_steps=%d, action_mode=%s, num_episodes=%d",
        num_steps,
        action_mode,
        num_episodes,
    )

    # Reset and set camera
    obs = env.reset()
    if render and hasattr(env, "viewer") and env.viewer is not None:
        try:
            env.viewer.set_camera(camera_id=camera_id)
        except Exception as e:
            logger.warning("Could not set camera ID %d: %s", camera_id, e)

    total_steps = 0
    total_reward = 0.0
    episode_reward = 0.0
    episodes_completed = 0
    episode_rewards: List[float] = []

    min_frame_time = 1.0 / max_frame_rate if max_frame_rate > 0 else 0.0

    while total_steps < num_steps:
        # Check episode limit
        if num_episodes > 0 and episodes_completed >= num_episodes:
            break

        step_start = time.time()

        # Sample and execute action
        action = sample_action(env, mode=action_mode)
        obs, reward, done, info = env.step(action)

        total_reward += reward
        episode_reward += reward
        total_steps += 1

        # Render frame
        if render:
            env.render()

        # Frame rate limiting
        if min_frame_time > 0:
            elapsed = time.time() - step_start
            sleep_time = min_frame_time - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

        # Handle episode termination
        if done:
            episodes_completed += 1
            episode_rewards.append(episode_reward)
            logger.info(
                "Episode %d completed at step %d (reward=%.4f)",
                episodes_completed,
                total_steps,
                episode_reward,
            )
            episode_reward = 0.0
            obs = env.reset()

        # Log progress periodically
        if total_steps % 1000 == 0:
            logger.info(
                "Step %d/%d | Cumulative reward: %.4f | Episodes: %d",
                total_steps,
                num_steps,
                total_reward,
                episodes_completed,
            )

    # Record final partial episode if not already done
    if episode_reward != 0.0:
        episode_rewards.append(episode_reward)

    stats = {
        "total_steps": total_steps,
        "total_episodes": episodes_completed,
        "total_reward": total_reward,
        "episode_rewards": episode_rewards,
        "final_obs": obs,
    }

    logger.info(
        "Simulation complete: %d steps, %d episodes, total_reward=%.4f",
        total_steps,
        episodes_completed,
        total_reward,
    )
    return stats
