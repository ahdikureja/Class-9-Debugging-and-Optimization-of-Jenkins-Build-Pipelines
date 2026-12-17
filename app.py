import os
import platform
import socket
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template

app = Flask(__name__)

STARTED_AT = datetime.now(timezone.utc)

STAGES = [
    ("Checkout", "Shallow clone from GitHub"),
    ("Build", "Python venv with cached packages"),
    ("Lint and test", "flake8 and pytest in parallel"),
    ("Docker build", "Slim image, non-root user"),
    ("Push", "Image sent to Docker Hub"),
    ("Deploy", "Container running on AWS EC2"),
]


def build_info():
    return {
        "build": os.environ.get("BUILD_NUMBER", "local"),
        "image": os.environ.get("IMAGE_TAG", "not set"),
        "commit": os.environ.get("GIT_COMMIT", "not set"),
        "container": socket.gethostname(),
        "python": platform.python_version(),
        "started": STARTED_AT.strftime("%d %b %Y, %H:%M UTC"),
    }


@app.route("/")
def home():
    return render_template("index.html", info=build_info(), stages=STAGES)


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/api/info")
def info():
    return jsonify(build_info())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
