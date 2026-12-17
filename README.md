# Class 9: AI-Assisted Debugging and Optimization of Jenkins Build Pipelines

A Dockerized Flask app that is checked out, tested, packaged and deployed automatically by a Jenkins CI/CD pipeline running on AWS EC2.

```
GitHub  ->  Jenkins (EC2)  ->  Docker Hub  ->  Flask app live on EC2 (port 5000)
```


---

## What the app shows

Instead of a single JSON message, the app serves a deployment status page:

- A "Shipped by Jenkins" header with a live status indicator
- The six pipeline stages the code went through, shown as a connected track
- Live deployment details passed in by Jenkins: build number, Git commit, Docker image tag, container ID, Python version and start time
- A health check at `/health` and build info as JSON at `/api/info`
- Responsive layout for phones, plus dark mode support

| Route | Returns |
|-------|---------|
| `/` | Deployment status page (HTML) |
| `/health` | `{"status": "ok"}` |
| `/api/info` | Build details as JSON |

---

## Pipeline stages

| # | Stage | What it does |
|---|-------|--------------|
| 1 | Checkout | Shallow clone (depth 1, no tags) of the `main` branch from GitHub |
| 2 | Build | Creates a Python virtual environment and installs dependencies using a persistent pip cache |
| 3 | Checks | Runs **Lint** (flake8) and **Test** (pytest) **in parallel** with `failFast true`; test results are published with JUnit |
| 4 | Docker Build | Builds the image and tags it with the build number and `latest` |
| 5 | Push | Logs in to Docker Hub with Jenkins credentials and pushes both tags |
| 6 | Deploy | Replaces the running container on EC2 and passes build details in as environment variables |

The `post` section always logs out of Docker and prunes dangling images, prints a clear message on success or failure, and cleans the workspace.

---

## Optimizations applied

| Technique | Why |
|-----------|-----|
| pip cache stored outside the workspace (`/var/lib/jenkins/.cache/pip`) | Packages aren't re-downloaded on every build |
| Docker layer order (`requirements.txt` copied before app code) | The dependency layer is reused when only code changes |
| Shallow git clone | Faster checkout |
| Parallel Lint and Test stages | Total time equals the longest branch, not the sum |
| Slim, pinned base image (`python:3.11-slim`) and `.dockerignore` | Smaller, predictable image |
| Separate `requirements-dev.txt` | Test and lint tools stay out of the production image |
| `buildDiscarder` and `docker image prune` | Keeps disk usage under control on EC2 |
| `timeout` and `disableConcurrentBuilds` | Stops hung or overlapping builds |

---

## Security practices

- **No secrets in code.** The Docker Hub login uses a Jenkins credential (`dockerhub-creds`) through `withCredentials`, and Jenkins masks the password in logs (`echo ****`).
- **Single-quoted `sh` blocks**, so the shell expands secret variables and Groovy never interpolates them.
- **`--password-stdin`** instead of `-p` for `docker login`.
- **Docker Hub access token** instead of the account password, so it can be revoked at any time.
- **Non-root user** inside the container.
- **Least privilege**: the GitHub repo is public, so checkout needs no credential at all.
- A token that was accidentally exposed in a screenshot was **deleted and replaced** right away.

---

## Project structure

```
.
├── app.py                 # Flask app: status page, /health, /api/info
├── templates/
│   └── index.html         # Deployment status page
├── tests/
│   └── test_app.py        # pytest tests (3)
├── requirements.txt       # Runtime dependency (Flask)
├── requirements-dev.txt   # pytest, flake8
├── Dockerfile
├── .dockerignore
├── .gitignore
└── Jenkinsfile
```

---

## How I set it up

### 1. Code on GitHub
Created the project, opened it in VS Code and pushed it to this public repository with `git add`, `git commit` and `git push`.

### 2. AWS EC2 server
- Ubuntu Server 24.04 LTS, `t3.small` (2 GB RAM), 20 GiB storage
- Security group inbound rules: SSH (22), Jenkins (8080), Flask app (5000)
- Connected with EC2 Instance Connect in the browser
- <img width="468" height="225" alt="image" src="https://github.com/user-attachments/assets/967eb6c3-7124-4072-a7aa-d93c94a39db3" />


### 3. Installed tools on EC2
Java 21, Jenkins LTS (using the 2026 repository signing key), Docker, Git and Python venv. The `jenkins` user was added to the `docker` group so pipelines can run Docker commands.

### 4. Jenkins setup
- Unlocked Jenkins and installed the suggested plugins
- Added a **Username with password** credential with ID `dockerhub-creds` (Docker Hub username and access token)
- Created a **Pipeline** job using **Pipeline script from SCM**, pointing at this repo, branch `*/main`, script path `Jenkinsfile`

### 5. Run
**Build Now**, then followed the console output until `Finished: SUCCESS`, and opened the app at `http://<EC2-PUBLIC-IP>:5000`.
<img width="468" height="225" alt="image" src="https://github.com/user-attachments/assets/aa65ecfb-4834-4f95-9efe-530ee7f93784" />
<img width="468" height="253" alt="image" src="https://github.com/user-attachments/assets/528d3a57-1625-4cfe-9271-ba2ee7d092b2" />
<img width="468" height="214" alt="image" src="https://github.com/user-attachments/assets/05bc5537-6aa6-4e8b-a34d-1d6dacf747c8" />


---

## Problems I hit and how I fixed them

Following the lecture method: find the failing stage, read the log from the bottom up, find the first error, fix one thing at a time, rebuild.

| Problem | Cause | Fix |
|---------|-------|-----|
| GitHub repo was empty after "Publish" in VS Code | Files were never committed or pushed | Ran `git add`, `git commit`, set the correct `origin` URL, then `git push` |
| Built-In Node went offline: *"Disk space is below threshold of 1.00 GiB … on /tmp"* | `/tmp` on the server is a small in-memory folder (~950 MB), below Jenkins's 1 GiB threshold | Pointed Jenkins's temp directory to the main disk (`-Djava.io.tmpdir=/var/lib/jenkins/tmp`) through a systemd override, restarted Jenkins, brought the node back online |
<img width="468" height="221" alt="image" src="https://github.com/user-attachments/assets/88563eb0-459c-4997-b380-65d835414614" />

| Forgot the Jenkins admin login | No saved password; the initial admin password file is removed after setup | Found the username in `/var/lib/jenkins/users/*/config.xml` and reset the password with a one-time Groovy init script, deleted afterwards |
| GitHub token page kept erroring | Temporary GitHub problem | Not needed: the repo is public, so I removed `credentialsId` from the checkout step |
| Push stage: `unauthorized: incorrect username or password` | The Jenkins credential held an old or incomplete Docker Hub token | Generated a fresh Docker Hub token and updated `dockerhub-creds` in Jenkins |
| App didn't load at port 5000 | App was running (`curl localhost:5000` worked), but the EC2 security group blocked port 5000 | Added an inbound rule for TCP 5000 |

---

## Using AI to debug

The five-part prompt from the lecture (Role, Context, Evidence, Task, Format):

> You are a Jenkins expert. I have a declarative pipeline for a Flask app built with Docker on EC2.
> The Push stage fails with this log: `<log, secrets masked>`.
> Explain the root cause and give the fix as numbered steps plus corrected code.

Rules I followed: include real log lines, ask about one problem at a time, and **never paste passwords, tokens or keys** into an AI tool.

---

## Run locally

```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest
python app.py   # http://localhost:5000
```

---

## What I learned

- Read Jenkins logs from the bottom up and fix the first failing stage
- Write clear, safe prompts for AI tools
- Fix one issue at a time and rebuild
- Speed up pipelines with caching and parallel stages
- Keep credentials out of code and out of logs
- Tell the difference between an app problem and a network/firewall problem by testing from inside the server first
