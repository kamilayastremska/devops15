import logging
import sys
import time

from flask import Flask, Response, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("deadlineflow")

app = Flask(__name__)

REQUESTS = Counter(
    "app_requests_total", "Total HTTP requests", ["method", "endpoint", "status"]
)
LATENCY = Histogram(
    "app_request_duration_seconds", "Request latency in seconds", ["endpoint"]
)

tasks = []


@app.before_request
def start_timer():
    g.start_time = time.time()


@app.after_request
def record_metrics(response):
    if request.path != "/metrics":
        REQUESTS.labels(request.method, request.path, response.status_code).inc()
        LATENCY.labels(request.path).observe(time.time() - g.start_time)
    return response


@app.route("/")
def index():
    log.info("GET / called")
    return jsonify(service="deadlineflow", status="ok")


@app.route("/health")
def health():
    return jsonify(status="healthy")


@app.route("/tasks", methods=["GET", "POST"])
def tasks_view():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        title = data.get("title")
        if not title:
            log.error("POST /tasks rejected: title is missing")
            return jsonify(error="title is required"), 400
        tasks.append({"title": title})
        log.info("Task added: %s", title)
        return jsonify(tasks[-1]), 201
    return jsonify(tasks)


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
