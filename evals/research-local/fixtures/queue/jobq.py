import json
import os
import threading
import time


class Queue:
    def __init__(self, path, lease_seconds=30, max_attempts=3, clock=time.time):
        self.path = path
        self.lease_seconds = lease_seconds
        self.max_attempts = max_attempts
        self.clock = clock
        self.lock = threading.Lock()
        self.jobs = {}
        self.dead = []
        self._load()

    def _load(self):
        if not os.path.exists(self.path):
            return
        with open(self.path) as log:
            for line in log:
                self._apply(json.loads(line))

    def _apply(self, event):
        kind, key = event["kind"], event["id"]
        if kind == "add":
            self.jobs[key] = {"body": event["body"], "attempts": 0, "lease": None}
        elif kind == "done":
            self.jobs.pop(key, None)
        elif kind == "fail":
            job = self.jobs[key]
            job["attempts"] += 1
            job["lease"] = None
            if job["attempts"] > self.max_attempts:
                self.dead.append(self.jobs.pop(key))

    def _write(self, event):
        with open(self.path, "a") as log:
            log.write(json.dumps(event) + "\n")

    def add(self, key, body):
        with self.lock:
            self._apply({"kind": "add", "id": key, "body": body})
            self._write({"kind": "add", "id": key, "body": body})

    def lease(self, worker):
        now = self.clock()
        for key, job in self.jobs.items():
            if job["lease"] is None or job["lease"][1] < now:
                job["lease"] = (worker, now + self.lease_seconds)
                return key, job["body"]
        return None

    def finish(self, key, worker):
        with self.lock:
            self._write({"kind": "done", "id": key})
            self._apply({"kind": "done", "id": key})

    def fail(self, key, worker):
        with self.lock:
            self._write({"kind": "fail", "id": key})
            self._apply({"kind": "fail", "id": key})
