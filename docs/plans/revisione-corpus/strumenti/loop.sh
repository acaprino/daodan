#!/bin/bash
# closes finished cases until 115 minutes are over; every pass is a new process, so a fix of the scripts is taken at once
cd /home/user/review; end=$((SECONDS+6900)); while [ $SECONDS -lt $end ]; do nice venv/bin/python close.py >> close.log 2>&1; sleep 90; done; tail -30 close.log
