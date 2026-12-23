#!/bin/bash
# snapshot of notes and reports on the project's shared folder (survives the container)
mkdir -p /mnt/project-files/revisione-esempi/lavoro
cd /home/user/review && tar --exclude=venv --exclude=baseline-examples --exclude='*.tar*' -czf /tmp/lavoro.tar.gz . && cp /tmp/lavoro.tar.gz /mnt/project-files/revisione-esempi/lavoro/lavoro.tar.gz && ls -la /mnt/project-files/revisione-esempi/lavoro/
