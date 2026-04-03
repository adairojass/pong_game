# Contributing Guide

Thanks for your interest in contributing.

## Setup

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install pygame
```

## Run

```bash
python main.py
```

## Coding Rules

- Keep code modular and readable.
- Preserve game behavior unless the change is intentional.
- Test gameplay manually after physics/input changes.
- Keep target FPS stable at 60.

## Pull Request Checklist

- Explain what changed and why.
- Include manual test steps.
- Update README when controls, setup, or behavior changes.
