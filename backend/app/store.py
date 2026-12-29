"""Storage for the runner's goal, logged runs and latest plan.

Two implementations behind one small interface (Repository pattern):
- JsonFileStore for local development, no AWS needed.
- DynamoStore for AWS (single-table, partition key = user id).
"""
from __future__ import annotations

import json
import os
import uuid
from decimal import Decimal
from typing import Any, Protocol

DEMO_USER = "demo"


class Store(Protocol):
    def get_goal(self, user: str) -> dict | None: ...
    def put_goal(self, user: str, goal: dict) -> dict: ...
    def list_runs(self, user: str) -> list[dict]: ...
    def add_run(self, user: str, run: dict) -> dict: ...
    def get_plan(self, user: str) -> dict | None: ...
    def put_plan(self, user: str, plan: dict) -> dict: ...
    def get_planned(self, user: str) -> list[dict]: ...
    def put_planned(self, user: str, planned: list[dict]) -> list[dict]: ...


class JsonFileStore:
    def __init__(self, path: str):
        self.path = path

    def _load(self) -> dict[str, Any]:
        if not os.path.exists(self.path):
            return {}
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def _save(self, data: dict[str, Any]) -> None:
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _user(self, data: dict, user: str) -> dict:
        u = data.setdefault(user, {"goal": None, "runs": [], "plan": None})
        u.setdefault("planned", [])
        return u

    def get_goal(self, user):
        return self._user(self._load(), user)["goal"]

    def put_goal(self, user, goal):
        data = self._load()
        self._user(data, user)["goal"] = goal
        self._save(data)
        return goal

    def list_runs(self, user):
        runs = self._user(self._load(), user)["runs"]
        return sorted(runs, key=lambda r: r["date"], reverse=True)

    def add_run(self, user, run):
        data = self._load()
        run = {"id": uuid.uuid4().hex[:8], **run}
        self._user(data, user)["runs"].append(run)
        self._save(data)
        return run

    def get_plan(self, user):
        return self._user(self._load(), user)["plan"]

    def put_plan(self, user, plan):
        data = self._load()
        self._user(data, user)["plan"] = plan
        self._save(data)
        return plan

    def get_planned(self, user):
        return self._user(self._load(), user)["planned"]

    def put_planned(self, user, planned):
        data = self._load()
        self._user(data, user)["planned"] = planned
        self._save(data)
        return planned


def _to_dynamo(obj):
    return json.loads(json.dumps(obj), parse_float=Decimal)


def _from_dynamo(obj):
    if isinstance(obj, list):
        return [_from_dynamo(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _from_dynamo(v) for k, v in obj.items()}
    if isinstance(obj, Decimal):
        return int(obj) if obj == obj.to_integral_value() else float(obj)
    return obj


class DynamoStore:
    """Items: pk=user, sk in {"GOAL", "PLAN", "PLANNED", "RUN#<date>#<id>"}."""

    def __init__(self, table_name: str, region: str):
        import boto3

        self.table = boto3.resource("dynamodb", region_name=region).Table(table_name)

    def _get(self, user, sk):
        item = self.table.get_item(Key={"pk": user, "sk": sk}).get("Item")
        return _from_dynamo(item["data"]) if item else None

    def _put(self, user, sk, data):
        self.table.put_item(Item={"pk": user, "sk": sk, "data": _to_dynamo(data)})
        return data

    def get_goal(self, user):
        return self._get(user, "GOAL")

    def put_goal(self, user, goal):
        return self._put(user, "GOAL", goal)

    def list_runs(self, user):
        from boto3.dynamodb.conditions import Key

        resp = self.table.query(
            KeyConditionExpression=Key("pk").eq(user) & Key("sk").begins_with("RUN#"),
            ScanIndexForward=False,
        )
        return [_from_dynamo(i["data"]) for i in resp.get("Items", [])]

    def add_run(self, user, run):
        run = {"id": uuid.uuid4().hex[:8], **run}
        return self._put(user, f"RUN#{run['date']}#{run['id']}", run)

    def get_plan(self, user):
        return self._get(user, "PLAN")

    def put_plan(self, user, plan):
        return self._put(user, "PLAN", plan)

    def get_planned(self, user):
        return self._get(user, "PLANNED") or []

    def put_planned(self, user, planned):
        return self._put(user, "PLANNED", planned)


def make_store(settings) -> Store:
    if settings.table_name:
        return DynamoStore(settings.table_name, settings.aws_region)
    return JsonFileStore(settings.data_file)
