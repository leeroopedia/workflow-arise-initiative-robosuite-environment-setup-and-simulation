"""
Observation inspection utilities.

Provides functions for examining and summarizing the observation
dictionaries returned by robosuite environments.
"""

import logging
from collections import OrderedDict
from typing import Any, Dict, List

import numpy as np

logger = logging.getLogger(__name__)


def inspect_observations(obs: Dict[str, Any], verbose: bool = True) -> Dict[str, Dict[str, Any]]:
    """
    Inspect and summarize the observation dictionary from a robosuite environment.

    Robosuite observations are flat dictionaries of numpy arrays keyed by
    observable names. Common keys include:
        - robot0_proprio-state: Robot proprioception (joint positions, velocities, EEF pose)
        - object-state: Task object states (positions, orientations)
        - robot0_eye_in_hand_image: Camera image (if use_camera_obs=True)

    Args:
        obs: Observation dictionary returned by env.reset() or env.step().
        verbose: If True, prints a formatted summary table to stdout.

    Returns:
        Dictionary mapping observation key names to their metadata:
            - shape: Array shape
            - dtype: Data type
            - min: Minimum value
            - max: Maximum value
            - mean: Mean value
    """
    summary: Dict[str, Dict[str, Any]] = {}

    for key in sorted(obs.keys()):
        value = obs[key]
        if isinstance(value, np.ndarray):
            entry = {
                "shape": value.shape,
                "dtype": str(value.dtype),
                "min": float(np.min(value)),
                "max": float(np.max(value)),
                "mean": float(np.mean(value)),
            }
        else:
            entry = {
                "shape": None,
                "dtype": type(value).__name__,
                "min": None,
                "max": None,
                "mean": None,
            }
        summary[key] = entry

    if verbose:
        _print_observation_table(summary)

    logger.info("Inspected %d observation keys", len(summary))
    return summary


def _print_observation_table(summary: Dict[str, Dict[str, Any]]) -> None:
    """Print a formatted table of observation summaries."""
    print("\n" + "=" * 80)
    print("OBSERVATION SUMMARY")
    print("=" * 80)
    print(f"{'Key':<40} {'Shape':<15} {'Dtype':<10} {'Min':>8} {'Max':>8} {'Mean':>8}")
    print("-" * 80)

    for key, meta in summary.items():
        shape_str = str(meta["shape"]) if meta["shape"] is not None else "N/A"
        dtype_str = meta["dtype"]
        min_str = f"{meta['min']:.3f}" if meta["min"] is not None else "N/A"
        max_str = f"{meta['max']:.3f}" if meta["max"] is not None else "N/A"
        mean_str = f"{meta['mean']:.3f}" if meta["mean"] is not None else "N/A"
        print(f"{key:<40} {shape_str:<15} {dtype_str:<10} {min_str:>8} {max_str:>8} {mean_str:>8}")

    print("=" * 80 + "\n")


def list_observation_keys(obs: Dict[str, Any]) -> List[str]:
    """
    Return a sorted list of observation key names.

    Args:
        obs: Observation dictionary.

    Returns:
        Sorted list of key strings.
    """
    return sorted(obs.keys())


def get_observation_dim(obs: Dict[str, Any], keys: List[str] = None) -> int:
    """
    Compute the total dimensionality of selected observation keys.

    Args:
        obs: Observation dictionary.
        keys: List of keys to include. If None, uses all keys that are
            1-D numpy arrays.

    Returns:
        Total number of elements across selected observation arrays.
    """
    if keys is None:
        keys = [k for k in obs if isinstance(obs[k], np.ndarray) and obs[k].ndim == 1]

    total_dim = 0
    for key in keys:
        if key in obs and isinstance(obs[key], np.ndarray):
            total_dim += obs[key].shape[0]

    logger.debug("Observation dimension: %d (from %d keys)", total_dim, len(keys))
    return total_dim
