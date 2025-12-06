#!/bin/bash

date=$(date +%F)
pipenv run \
    python -m bumperbot \
    --config config/config.local.yaml \
    --output pr_slack_$date.md \
    --format slack; 
cat pr_slack_$date.md
