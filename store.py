"""Atomic JSON persistence for workflow state (crash-safe writes)."""
import json
import os


class JsonStore:
    """Persisted state store; every save is atomic via os.replace."""

    def __init__(self, path):
        self.path = path
        self.data = {}
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as fh:
                self.data = json.load(fh)

    def get(self, key, default=None):
        return self.data.get(key, default)

    def put(self, key, value):
        self.data[key] = value
        self.save()

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.data, fh, sort_keys=True)
        os.replace(tmp, self.path)

    def reload(self):
        self.__init__(self.path)
        return self.data
