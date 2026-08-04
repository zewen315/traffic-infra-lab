import os
import random
import socket
import threading
import time

import redis
from flask import Flask, jsonify

app = Flask(__name__)

REDIS_ADDR = os.environ.get("REDIS_ADDR", "redis:6379")
REDIS_HOST, REDIS_PORT = REDIS_ADDR.split(":")
QUEUE_KEY = "tasks"

r = redis.Redis(host=REDIS_HOST, port=int(REDIS_PORT), decode_responses=True)
POD_NAME = socket.gethostname()

state_lock = threading.Lock()
state = {"processed": 0, "last_task": None}


def consume_forever():
    while True:
        item = r.blpop(QUEUE_KEY, timeout=5)
        if item is None:
            continue
        _, task_id = item

        # simulate variable work so replicas visibly interleave
        time.sleep(random.uniform(0.1, 0.5))

        with state_lock:
            state["processed"] += 1
            state["last_task"] = task_id

        print(f"[{POD_NAME}] processed task {task_id} (total={state['processed']})", flush=True)


@app.get("/health")
def health():
    return jsonify(status="ok", pod=POD_NAME)


@app.get("/status")
def status():
    with state_lock:
        return jsonify(pod=POD_NAME, **state)


if __name__ == "__main__":
    threading.Thread(target=consume_forever, daemon=True).start()
    app.run(host="0.0.0.0", port=8080)
