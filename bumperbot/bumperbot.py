#!/usr/bin/env python3
"""
AI Pipelines Pull Request Bumper Bot

This script monitors GitHub repositories for open PRs authored by AI Pipelines team members
and generates a markdown-formatted summary for sharing in Slack or other messaging apps.
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set

import yaml
from github import Auth, Github
from github.GithubException import GithubException, UnknownObjectException


class PRBumperBot:
    """Bot to monitor and summarize open PRs for AI Pipelines team."""

    def __init__(self, config_path: str, github_token: str = None):
        """
        Initialize the PR Bumper Bot.

        Args:
            config_path: Path to the YAML configuration file
            github_token: GitHub personal access token (optional, can use env var)
        """
        self.config = self._load_config(config_path)
        self.github_token = github_token or os.getenv("GITHUB_TOKEN")
        
        if not self.github_token:
            print("Warning: No GitHub token provided. API rate limits will be restricted.", file=sys.stderr)
            print("Set GITHUB_TOKEN environment variable or use --token flag for authenticated requests.", file=sys.stderr)
            self.github = Github()
        else:
            auth = Auth.Token(self.github_token)
            self.github = Github(auth=auth)

        self.repositories = self.config.get("bumpbot", {}).get("repositories", [])
        self.authors = set(self.config.get("bumpbot", {}).get("authors", []))

    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file."""
        config_file = Path(config_path)
        if not config_file.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_file, "r") as f:
            return yaml.safe_load(f)

    def _get_pr_labels(self, pr) -> List[str]:
        """Extract label names from a PR."""
        return [label.name for label in pr.labels]

    def _has_do_not_merge_label(self, pr) -> bool:
        """Check if PR has a do-not-merge label."""
        labels = self._get_pr_labels(pr)
        do_not_merge_patterns = [
            "do-not-merge",
            "do not merge",
            "dnm",
            "wip",
            "work-in-progress",
            "work in progress"
        ]
        return any(
            any(pattern in label.lower() for pattern in do_not_merge_patterns)
            for label in labels
        )

    def _get_team_assignees(self, pr) -> List[str]:
        """Get assignees who are part of the AI Pipelines team."""
        assignees = []
        for assignee in pr.assignees:
            if assignee.login in self.authors:
                assignees.append(assignee.login)
        return assignees

    def _get_pr_comment_count(self, pr) -> int:
        """Get the total number of comments on a PR (review comments + issue comments)."""
        try:
            return pr.comments + pr.review_comments
        except Exception as e:
            print(f"Warning: Could not get comment count for PR #{pr.number}: {e}", file=sys.stderr)
            return 0

    def _format_pr_as_table_row(self, repo_name: str, pr) -> str:
        """
        Format a single PR summary as a table row.

        Args:
            repo_name: Repository name (e.g., "kubeflow/pipelines")
            pr: GitHub PR object

        Returns:
            Markdown table row for the PR
        """
        labels = self._get_pr_labels(pr)
        team_assignees = self._get_team_assignees(pr)
        comment_count = self._get_pr_comment_count(pr)
        updated_ago = self._time_ago(pr.updated_at)
        
        # PR title with link
        pr_link = f"[#{pr.number}]({pr.html_url})"
        title = pr.title
        
        # Author
        author = f"@{pr.user.login}"
        
        # Labels
        if labels:
            label_tags = " ".join([f"`{label}`" for label in labels[:3]])  # Limit to 3 labels
            if len(labels) > 3:
                label_tags += f" +{len(labels) - 3}"
        else:
            label_tags = "-"
        
        # Comments
        comments = f"{comment_count} 💬"
        
        # Team assignees
        if team_assignees:
            assignees = " ".join([f"@{assignee}" for assignee in team_assignees])
        else:
            assignees = "-"
        
        # Updated time
        updated = updated_ago
        
        return f"| {pr_link} | {title} | {author} | {label_tags} | {comments} | {assignees} | {updated} |"

    def _format_pr_as_list_item(self, repo_name: str, pr) -> str:
        """
        Format a single PR summary as a list item (one-line format).

        Args:
            repo_name: Repository name (e.g., "kubeflow/pipelines")
            pr: GitHub PR object

        Returns:
            Markdown-formatted PR summary (single line)
        """
        labels = self._get_pr_labels(pr)
        team_assignees = self._get_team_assignees(pr)
        comment_count = self._get_pr_comment_count(pr)
        updated_ago = self._time_ago(pr.updated_at)
        
        # Build compact one-line summary
        parts = [f"[#{pr.number}]({pr.html_url}) {pr.title}"]
        parts.append(f"@{pr.user.login}")
        
        if labels:
            label_tags = " ".join([f"`{label}`" for label in labels[:3]])  # Limit to 3 labels
            if len(labels) > 3:
                label_tags += f" +{len(labels) - 3} more"
            parts.append(label_tags)
        
        parts.append(f"{comment_count} 💬")
        
        if team_assignees:
            assignee_mentions = " ".join([f"@{assignee}" for assignee in team_assignees])
            parts.append(f"👤 {assignee_mentions}")
        
        parts.append(f"🕐 {updated_ago}")
        
        return "- " + " | ".join(parts)

    def _format_pr_as_slack_item(self, repo_name: str, pr) -> str:
        """
        Format a single PR summary for Slack (simplified single-line format).

        Args:
            repo_name: Repository name (e.g., "kubeflow/pipelines")
            pr: GitHub PR object

        Returns:
            Single-line format with markdown link suitable for pasting
        """
        updated_ago = self._time_ago(pr.updated_at)
        author = pr.user.login
        team_assignees = self._get_team_assignees(pr)
        
        # Use markdown link format: [title](url)
        line = f"• [{pr.title}]({pr.html_url}) (@{author}, {updated_ago})"
        
        if team_assignees:
            assignees_str = ", ".join([f"@{a}" for a in team_assignees])
            line += f" → {assignees_str}"
        
        return line

    def _time_ago(self, dt: datetime) -> str:
        """Calculate human-readable time difference."""
        now = datetime.now(dt.tzinfo)
        diff = now - dt
        
        days = diff.days
        hours = diff.seconds // 3600
        
        if days > 0:
            return f"{days} day{'s' if days != 1 else ''}"
        elif hours > 0:
            return f"{hours} hour{'s' if hours != 1 else ''}"
        else:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''}"

    def fetch_team_prs(self) -> Dict[str, List]:
        """
        Fetch open PRs for all configured repositories.

        Returns:
            Dictionary mapping repository names to lists of PR objects
        """
        team_prs = {}
        
        for repo_name in self.repositories:
            print(f"Fetching PRs from {repo_name}...", file=sys.stderr)
            try:
                repo = self.github.get_repo(repo_name)
                pulls = repo.get_pulls(state="open", sort="updated", direction="desc")
                
                # Filter PRs by team member authors and exclude do-not-merge
                team_authored_prs = [
                    pr for pr in pulls
                    if pr.user and pr.user.login in self.authors
                    and not self._has_do_not_merge_label(pr)
                ]
                
                if team_authored_prs:
                    team_prs[repo_name] = team_authored_prs
                    print(f"  Found {len(team_authored_prs)} team PR(s)", file=sys.stderr)
                else:
                    print(f"  No team PRs found", file=sys.stderr)
                    
            except UnknownObjectException:
                print(f"  Error: Repository '{repo_name}' not found or not accessible", file=sys.stderr)
            except GithubException as e:
                print(f"  Error fetching PRs: {e}", file=sys.stderr)
        
        return team_prs

    def generate_summary(self, team_prs: Dict[str, List], format_style: str = "table") -> str:
        """
        Generate markdown-formatted summary of all team PRs.

        Args:
            team_prs: Dictionary mapping repository names to lists of PR objects
            format_style: Output format style - "table", "list", or "slack" (default: "table")

        Returns:
            Markdown-formatted summary string (or plain text for slack format)
        """
        if not team_prs:
            if format_style == "slack":
                return "No open PRs found from team members! 🎉"
            return "# AI Pipelines Team PRs\n\nNo open PRs found from team members! 🎉\n"
        
        # Count total PRs
        total_prs = sum(len(prs) for prs in team_prs.values())
        
        # Slack format - simplified plain text
        if format_style == "slack":
            summary = f"📋 AI Pipelines Team PRs ({total_prs} open)\n\n"
            
            for repo_name in sorted(team_prs.keys()):
                prs = team_prs[repo_name]
                summary += f"*{repo_name}*\n"
                
                for pr in prs:
                    summary += self._format_pr_as_slack_item(repo_name, pr)
                    summary += "\n"
                
                summary += "\n"
            
            return summary.rstrip() + "\n"
        
        # Markdown formats (table and list)
        summary = "# AI Pipelines Team PRs\n\n"
        summary += f"**Total**: {total_prs} open PR{'s' if total_prs != 1 else ''} | "
        summary += f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        
        # Choose formatter based on style
        if format_style == "list":
            formatter = self._format_pr_as_list_item
        else:
            formatter = self._format_pr_as_table_row
        
        # Group PRs by repository
        for repo_name in sorted(team_prs.keys()):
            prs = team_prs[repo_name]
            summary += f"### {repo_name} ({len(prs)})\n\n"
            
            # Add table header for table format
            if format_style == "table":
                summary += "| PR | Title | Author | Labels | 💬 | Assignees | Updated |\n"
                summary += "|:---|:------|:-------|:-------|:--:|:----------|:--------|\n"
            
            # Format PRs
            for pr in prs:
                summary += formatter(repo_name, pr)
                summary += "\n"
            
            summary += "\n"
        
        return summary

    def run(self, output_file: str = None, format_style: str = "table") -> str:
        """
        Run the PR bumper bot and generate the summary.

        Args:
            output_file: Optional path to save the markdown output
            format_style: Output format style - "table" or "list" (default: "table")

        Returns:
            Markdown-formatted summary
        """
        print("Starting PR Bumper Bot...\n", file=sys.stderr)
        
        # Fetch PRs
        team_prs = self.fetch_team_prs()
        
        # Generate summary
        print(f"\nGenerating summary (format: {format_style})...\n", file=sys.stderr)
        summary = self.generate_summary(team_prs, format_style=format_style)
        
        # Output results
        if output_file:
            output_path = Path(output_file)
            output_path.write_text(summary)
            print(f"Summary saved to: {output_file}", file=sys.stderr)
        
        return summary


def main():
    """Main entry point for the PR Bumper Bot CLI."""
    parser = argparse.ArgumentParser(
        description="AI Pipelines Pull Request Bumper Bot - Monitor and summarize team PRs"
    )
    parser.add_argument(
        "-c", "--config",
        default="config/config.local.yaml",
        help="Path to configuration YAML file (default: config/config.local.yaml)"
    )
    parser.add_argument(
        "-t", "--token",
        help="GitHub personal access token (or set GITHUB_TOKEN env var)"
    )
    parser.add_argument(
        "-o", "--output",
        help="Output file path for markdown summary (prints to stdout if not specified)"
    )
    parser.add_argument(
        "-f", "--format",
        choices=["table", "list", "slack"],
        default="table",
        help="Output format style: 'table' for table format, 'list' for bullet list, 'slack' for simplified Slack-friendly format (default: table)"
    )
    
    args = parser.parse_args()
    
    try:
        bot = PRBumperBot(config_path=args.config, github_token=args.token)
        summary = bot.run(output_file=args.output, format_style=args.format)
        
        # Print to stdout if no output file specified
        if not args.output:
            print(summary)
            
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()


