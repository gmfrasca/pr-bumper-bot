"""
Entry point for running the PR Bumper Bot as a module.

Usage:
    python -m bumperbot
    python -m bumperbot --config config/config.local.yaml
    python -m bumperbot --format list --output pr-summary.md
"""

from bumperbot.bumperbot import main

if __name__ == "__main__":
    main()

