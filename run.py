#!/usr/bin/env python3
"""
Example usage of the PR Bumper Bot.

This script demonstrates how to use the PRBumperBot class programmatically.

Note: You can also run the bot as a module:
    python -m bumperbot --help
"""

import os
from bumperbot.bumperbot import PRBumperBot


def main():
    """Example usage of the PR Bumper Bot."""
    
    # Initialize the bot with config file
    # GitHub token will be read from GITHUB_TOKEN environment variable
    config_path = "config/config.local.yaml"
    
    print("Initializing PR Bumper Bot...")
    bot = PRBumperBot(config_path=config_path)
    
    # Fetch team PRs from all configured repositories
    print("\nFetching team PRs...")
    team_prs = bot.fetch_team_prs()
    
    # Display count
    total_prs = sum(len(prs) for prs in team_prs.values())
    print(f"\nFound {total_prs} open PRs from team members across {len(team_prs)} repositories")
    
    # Generate and print the summary
    print("\nGenerating markdown summary...\n")
    summary = bot.generate_summary(team_prs)
    print(summary)
    
    # Optionally save to a file
    output_file = "pr-summary.md"
    with open(output_file, "w") as f:
        f.write(summary)
    print(f"\nSummary also saved to: {output_file}")


if __name__ == "__main__":
    # Make sure GITHUB_TOKEN is set
    if not os.getenv("GITHUB_TOKEN"):
        print("Warning: GITHUB_TOKEN not set. API rate limits will be restricted.")
        print("Set it with: export GITHUB_TOKEN='your_token_here'")
        print()
    
    main()


