# Quick Start Guide

Get up and running with the PR Bumper Bot in 3 minutes!

## 1. Install Dependencies

### Option A: Using the setup script (recommended)

```bash
./setup.sh
source .venv/bin/activate
```

### Option B: Manual installation

```bash
pip install -r requirements.txt
```

## 2. Set Your GitHub Token

```bash
export GITHUB_TOKEN="your_github_personal_access_token"
```

**Don't have a token?** Create one at: https://github.com/settings/tokens

For public repos, you don't need any special permissions. For private repos, enable the `repo` scope.

## 3. Run the Bot

```bash
# Print table format summary to terminal (default)
python -m bumperbot

# Save table format to a file
python -m bumperbot --output pr-summary.md

# Use list format instead
python -m bumperbot --format list --output pr-list.md
```

## Example Output

```markdown
# AI Pipelines Team PRs

**Total**: 2 open PRs | **Generated**: 2025-12-04 10:30

### someorg/somerepo (1)

- [#12345](https://github.com/someorg/somerepo/pull/12345) Add new feature | @user1 | `enhancement` `backend` | 3 💬 | 👤 @user2 | 🕐 5 hours

### differentorg/differentrepo (1)

- [#456](https://github.com/differentorg/differentrepo/456) Fix integration tests | @user3 | `tests` | 1 💬 | 🕐 1 day
```

## Configuration

Edit `config/config.local.yaml` to customize:

- Which repositories to monitor
- Which GitHub users are on your team

## Tips

- **Rate Limits**: Always use a GitHub token to avoid hitting rate limits (60 req/hour without, 5000 req/hour with token)
- **Automation**: Set up a cron job to run this weekly and email the results
- **Slack**: Copy the markdown output directly into Slack for nicely formatted messages

## Troubleshooting

**Problem**: `ModuleNotFoundError: No module named 'github'`  
**Solution**: Install dependencies with `pip install -r requirements.txt`

**Problem**: `Config file not found`  
**Solution**: Run from the repository root, or use `--config` to specify the path

**Problem**: Rate limit errors  
**Solution**: Set your `GITHUB_TOKEN` environment variable

---

For more details, see the full [README.md](README.md)


