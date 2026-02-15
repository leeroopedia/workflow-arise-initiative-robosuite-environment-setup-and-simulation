# Robosuite Environment Setup and Simulation

> Create, configure, and run MuJoCo-based robot manipulation simulations using the robosuite framework.

## Overview

### What is this?

This workflow provides a structured process for setting up and running robot manipulation simulations with [robosuite](https://robosuite.ai/). It walks through selecting a task environment and robot, configuring controllers, creating the simulation, running an action-observation loop, and inspecting the results. It is the foundational entry point for working with robosuite.

### Why use this?

Setting up a robosuite simulation involves multiple coordinated steps: choosing from 11+ task environments and 13+ robot models, configuring composite controllers with the correct JSON configs, passing the right parameters to the environment factory, and properly managing the reset-step-render loop. This workflow encapsulates those steps into a clean, configurable pipeline so you can get a simulation running without digging through the framework internals.

### When to use this?

Use this workflow when you need to:

- Set up a robosuite simulation for the first time
- Evaluate a new robot-task combination
- Create a basic simulation loop for testing controllers or policies
- Understand the observation and action spaces before training

**Example use cases:**
- Quickly visualize how the Panda robot performs the Lift task with random actions
- Inspect observation dimensions for a Stack environment before designing an RL policy
- Test different controller types (OSC_POSE, JOINT_POSITION, etc.) on a Door task
- Run headless simulations for benchmarking action throughput

---

## Quick Start

### Prerequisites

- Python 3.10+
- MuJoCo (installed automatically with the `mujoco` pip package)
- A display server for on-screen rendering, or use `--no-render` for headless mode

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-arise-initiative-robosuite-environment-setup-and-simulation.git
cd workflow-arise-initiative-robosuite-environment-setup-and-simulation
pip install -r requirements.txt
```

### Basic Usage

```bash
# Run with defaults (Lift task, Panda robot, random actions, on-screen rendering)
python scripts/run_simulation.py

# Run with a specific environment and robot
python scripts/run_simulation.py --env-name Stack --robots Sawyer --num-steps 5000

# Run headless (no display required)
python scripts/run_simulation.py --no-render --num-steps 1000

# Use a YAML configuration file
python scripts/run_simulation.py --config config/default.yaml

# Interactive mode (CLI prompts for environment/robot selection)
python scripts/run_simulation.py --interactive
```

---

## Project Structure

```
workflow-arise-initiative-robosuite-environment-setup-and-simulation/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default simulation parameters
├── src/
│   ├── __init__.py
│   ├── environment/
│   │   ├── __init__.py
│   │   ├── selector.py           # Environment and robot selection
│   │   └── factory.py            # Controller loading and env creation
│   ├── simulation/
│   │   ├── __init__.py
│   │   ├── loop.py               # Core simulation loop
│   │   └── observer.py           # Observation inspection utilities
│   └── utils/
│       ├── __init__.py
│       └── config.py             # YAML config loading and merging
└── scripts/
    ├── run_simulation.py         # Main entry point
    ├── list_environments.py      # Discover available envs/robots
    └── inspect_env.py            # Inspect action/observation spaces
```

**Why this structure?** The workflow follows a clear 5-step execution flow (select → configure → create → run → inspect). The `src/environment/` module handles Steps 1–3 (selection and creation), `src/simulation/` handles Steps 4–5 (running and observing), and `scripts/` provides entry points that compose these modules together. Configuration is separated into `config/` so simulation parameters can be changed without modifying code.

---

## Configuration

Configuration can be provided via YAML file, CLI arguments, or both (CLI overrides YAML values).

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `environment.name` | Robosuite task environment name | `Lift` |
| `environment.robots` | Robot model name | `Panda` |
| `environment.controller` | Controller type (null = robot default) | `null` |
| `rendering.has_renderer` | Enable on-screen rendering | `true` |
| `rendering.use_camera_obs` | Include camera images in observations | `false` |
| `simulation.control_freq` | Control frequency in Hz | `20` |
| `simulation.horizon` | Max episode length (timesteps) | `1000` |
| `simulation.reward_shaping` | Enable dense reward signals | `false` |
| `loop.num_steps` | Total simulation steps | `10000` |
| `loop.max_frame_rate` | Max rendering FPS (0 = unlimited) | `25` |
| `loop.action_mode` | Action generation: `random` or `zero` | `random` |
| `loop.num_episodes` | Number of episodes (0 = continuous) | `0` |

See [`config/default.yaml`](config/default.yaml) for the full configuration file with comments.

---

## Detailed Usage

### Step-by-Step Guide

The workflow follows five steps that correspond to the robosuite usage pattern:

**Step 1 — Select Environment and Robot**

Choose from registered manipulation tasks (Lift, Stack, Door, PickPlace, NutAssembly, Wipe, ToolHang, etc.) and robot models (Panda, Sawyer, UR5e, IIWA, Jaco, Kinova3, etc.). Use `--interactive` for CLI menus or specify directly via `--env-name` and `--robots`.

```bash
# Discover what's available
python scripts/list_environments.py
```

**Step 2 — Configure Controller**

Each robot has a default composite controller (e.g., BASIC for most arms). Override with `--controller` to test alternatives like WHOLE_BODY_IK. Part controllers include OSC_POSE, OSC_POSITION, JOINT_POSITION, JOINT_VELOCITY, and JOINT_TORQUE.

**Step 3 — Create Environment**

The environment is created via `robosuite.make()`, which assembles the full MuJoCo scene: Arena (workspace), Robot (with gripper), and task Objects.

**Step 4 — Run Simulation Loop**

The loop repeatedly samples actions, calls `env.step(action)`, and renders. Random actions demonstrate the environment dynamics; zero actions show the rest state.

**Step 5 — Inspect Observations**

After running, observation keys and statistics are printed. Use the inspection script for a quick look without running a full simulation:

```bash
python scripts/inspect_env.py --env-name Lift --robots Panda
```

### Advanced Options

```bash
# Run 3 complete episodes with reward shaping
python scripts/run_simulation.py --env-name Lift --robots Panda \
    --num-episodes 3 --config config/default.yaml

# Zero-action baseline (robot stays still)
python scripts/run_simulation.py --action-mode zero --num-steps 500

# High control frequency
python scripts/run_simulation.py --control-freq 50 --max-frame-rate 0

# Bimanual task (set env_configuration in config YAML)
# Edit config/default.yaml: environment.name: TwoArmLift, environment.env_configuration: opposed
python scripts/run_simulation.py --config config/default.yaml
```

---

## Development

### Running Tests

```bash
pytest tests/
```

### Code Style

This project follows PEP 8 conventions with type hints on all function signatures.

```bash
# Lint check
flake8 src/ scripts/
# Type check
mypy src/ scripts/
```

---

## References

- [robosuite Documentation](https://robosuite.ai/docs/overview.html)
- [robosuite GitHub Repository](https://github.com/ARISE-Initiative/robosuite)
- [robosuite: A Modular Simulation Framework and Benchmark for Robot Learning](https://arxiv.org/abs/2009.12293)
- [MuJoCo Physics Engine](https://mujoco.org/)

---

## License

This workflow is provided under the MIT License. The underlying [robosuite](https://github.com/ARISE-Initiative/robosuite) framework has its own license terms.
