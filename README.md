# AI-Powered Jenkins CI Pipeline: Troubleshooting and Optimization

Class 9 project (Plus W IT & Japanese language course). A Dockerized Flask app built,
tested and deployed by a Jenkins pipeline on AWS EC2:

GitHub -> Jenkins -> Docker Hub -> Flask (EC2)

## Pipeline stages
Checkout (shallow) -> Build (venv + pip cache) -> Checks (Lint + Test in parallel)
-> Docker Build -> Push (Docker Hub) -> Deploy (EC2, port 5000)

## Faults found and fixed
| Area | Fault | Fix |
|------|-------|-----|
| Jenkinsfile | Syntax error | _describe your fix_ |
| GitHub | Wrong checkout credential | _..._ |
| Dependencies | Missing package | _..._ |
| Docker | Broken Dockerfile | _..._ |
| Registry | Bad Docker Hub login | _..._ |
| Tests | Failing test | _..._ |
| Webhook | Trigger not firing | _..._ |
| Security | Plain-text credentials | Moved to Jenkins credentials + withCredentials |

## Optimization results
| Metric | Before | After |
|--------|--------|-------|
| Build time | | |
| Docker image size | | |
| Failed stages | | |
| Secrets in code | | 0 |

## Optimizations applied
- pip cache kept outside the workspace
- Docker layer caching (requirements copied before code)
- Shallow git clone
- Lint and tests run in parallel with failFast
- Slim, pinned base image, non-root user, .dockerignore

## How I used AI
Example prompt (Role, Context, Evidence, Task, Format):
> You are a Jenkins expert. I have a declarative pipeline for a Flask app built with Docker on EC2.
> The Docker Build stage fails with this log: <log, secrets masked>.
> Explain the root cause and give the fix as numbered steps plus corrected code.

## Run locally
```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest
python app.py   # http://localhost:5000
```
