import os
import socket
import uuid

import redis
from flask import Flask, jsonify

app = Flask(__name__)

REDIS_ADDR = os.environ.get("REDIS_ADDR", "redis:6379")
REDIS_HOST, REDIS_PORT = REDIS_ADDR.split(":")
QUEUE_KEY = "tasks"

r = redis.Redis(host=REDIS_HOST, port=int(REDIS_PORT), decode_responses=True)
POD_NAME = socket.gethostname()


@app.get("/health")
def health():
    return jsonify(status="ok", pod=POD_NAME)


@app.get("/")
def info():
    queue_length = r.llen(QUEUE_KEY)
    return jsonify(service="api", pod=POD_NAME, queue_length=queue_length)


@app.post("/tasks")
def create_task():
    task_id = str(uuid.uuid4())
    r.rpush(QUEUE_KEY, task_id)
    return jsonify(task_id=task_id, queued_by=POD_NAME), 202


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
