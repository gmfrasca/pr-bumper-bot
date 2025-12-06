# AI Pipelines Pull Request Bumper bot

The intent of this bot is to help address PR staleness and alert AI Pipelines team members of any open PRs that the AIP team has open.

## Design
In its first stage, this will simply be a python script that reads in a config YAML, found in `config/config.local.yaml`, that has a list of GitHub repositories to monitor, and a different list of GitHub usernames, which maps to members of the AI Pipelines team.  

For each repo listed in this config, the script will do the following:

1. Retrieve a list of all open PRs
1. Filter out PRs not authored by one of the members listed in the config YAML
1. Generate a summary of the PR
  - This should include the PR title, tags, and number of comments.
  - This should also include any assignees, if they are also part of the member list in the config YAML
  - Finally, the summary should provide a hyperlink to the review
1. The script will then create a markdown-formatted message, which can be copied and posted into Slack or some other messaging app

The initial iteration of this will be a simple python script, which will be contained in the `bumperbot` directory
