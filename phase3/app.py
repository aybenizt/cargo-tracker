"""Simple REST API for the cargo tracking system (Phase 3).

Uses the Phase 2 domain classes and exposes CRUD endpoints for cargo items
and containers. Follows a stateless, JSON-based design without attach/watch
mechanisms.
"""

from __future__ import annotations

import json
import os
import sys
from itertools import count
from threading import RLock
from typing import Any, Dict, List, Optional, Tuple

from flask import Flask, jsonify, request

# Make sure Phase 2 modules are importable when running from the repo root
BASE_DIR = os.path.dirname(__file__)
PHASE2_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "phase2"))
if PHASE2_DIR not in sys.path:
    sys.path.insert(0, PHASE2_DIR)

from cargo_item import CargoDirectory, CargoItem  # type: ignore  # noqa: E402
from container import Container  # type: ignore  # noqa: E402
from tracker import Tracker  # type: ignore  # noqa: E402

app = Flask(__name__)

_model_lock = RLock()
_directory = CargoDirectory()
_containers: Dict[str, Container] = {}
_tracker_seq = count(1)


def _success(value: Any, status: int = 200):
    return jsonify({"result": "success", "value": value}), status


def _error(reason: str, status: int = 400):
    return jsonify({"result": "error", "reason": reason}), status


def _serialize_item(item: CargoItem) -> Dict[str, Any]:
    try:
        return json.loads(item.get())
    except Exception:
        # Fallback snapshot if the object's get() fails for any reason
        return {
            "id": getattr(item, "trackingId", lambda: None)(),
            "owner": getattr(item, "owner", None),
            "state": getattr(item, "state", None),
        }


def _serialize_container(cont: Container) -> Dict[str, Any]:
    item_ids: List[str] = []
    for item in list(getattr(cont, "_items", [])):
        if hasattr(item, "trackingId") and callable(item.trackingId):
            item_ids.append(item.trackingId())
        elif hasattr(item, "getid") and callable(item.getid):
            try:
                item_ids.append(item.getid())
            except Exception:
                item_ids.append(str(item))
        else:
            item_ids.append(str(item))

    return {
        "cid": cont.cid,
        "description": cont.description,
        "type": cont.type,
        "loc": list(cont.loc),
        "items": item_ids,
        "deleted": getattr(cont, "_deleted", False),
    }


@app.route("/health", methods=["GET"])
def health():
    return _success({"status": "ok"})


# ----------------------------- Item endpoints ----------------------------- #

@app.route("/items", methods=["POST"])
def create_item():
    data = request.get_json(silent=True) or {}
    required = ["sendernam", "recipnam", "recipaddr", "owner"]
    missing = [field for field in required if not data.get(field)]
    if missing:
        return _error(f"Missing fields: {', '.join(missing)}", 400)

    try:
        with _model_lock:
            item_id = _directory.create(
                sendernam=data["sendernam"],
                recipnam=data["recipnam"],
                recipaddr=data["recipaddr"],
                owner=data["owner"],
            )
            item = _directory.get(item_id)
    except Exception as exc:
        return _error(str(exc), 400)

    return _success({"id": item_id, "item": _serialize_item(item)}, 201)


@app.route("/items", methods=["GET"])
def list_items():
    with _model_lock:
        payload = [json.loads(raw) for _, raw in _directory.list()]
    return _success(payload)


@app.route("/items/<item_id>", methods=["GET"])
def get_item(item_id: str):
    try:
        with _model_lock:
            item = _directory.get(item_id)
            snapshot = _serialize_item(item)
    except KeyError:
        return _error(f"Item '{item_id}' not found", 404)
    return _success(snapshot)


@app.route("/items/<item_id>", methods=["PUT"])
def update_item(item_id: str):
    updates = request.get_json(silent=True) or {}
    if not isinstance(updates, dict) or not updates:
        return _error("No updates supplied", 400)

    try:
        with _model_lock:
            item = _directory.get(item_id)
            item.update(**updates)
            snapshot = _serialize_item(item)
    except KeyError:
        return _error(f"Item '{item_id}' not found", 404)
    except Exception as exc:
        return _error(str(exc), 400)

    return _success(snapshot)


@app.route("/items/<item_id>", methods=["DELETE"])
def delete_item(item_id: str):
    try:
        with _model_lock:
            if item_id not in _directory._items:
                return _error(f"Item '{item_id}' not found", 404)
            _directory.delete(item_id)
    except Exception as exc:
        return _error(str(exc), 400)

    return _success({"id": item_id})


@app.route("/items/<item_id>/complete", methods=["POST"])
def complete_item(item_id: str):
    try:
        with _model_lock:
            item = _directory.get(item_id)
            item.complete()
            snapshot = _serialize_item(item)
    except KeyError:
        return _error(f"Item '{item_id}' not found", 404)
    except Exception as exc:
        return _error(str(exc), 400)

    return _success(snapshot)


@app.route("/items/<item_id>/container", methods=["PUT"])
def set_item_container(item_id: str):
    data = request.get_json(silent=True) or {}
    if "container_id" not in data:
        return _error("'container_id' is required (null to unload)", 400)

    target_cid = data.get("container_id")

    try:
        with _model_lock:
            item = _directory.get(item_id)
            current_container = getattr(item, "_container", None)

            if target_cid is None:
                if current_container is not None:
                    current_container.unload([item])
                snapshot = _serialize_item(item)
                return _success(snapshot)

            cont = _containers.get(target_cid)
            if cont is None:
                return _error(f"Container '{target_cid}' not found", 404)

            if current_container is not None and current_container is not cont:
                current_container.unload([item])

            cont.load([item])
            snapshot = _serialize_item(item)
    except KeyError:
        return _error(f"Item '{item_id}' not found", 404)
    except Exception as exc:
        return _error(str(exc), 400)

    return _success(snapshot)


# --------------------------- Container endpoints -------------------------- #

@app.route("/containers", methods=["POST"])
def create_container():
    data = request.get_json(silent=True) or {}
    required = ["cid", "description", "type", "loc"]
    missing = [field for field in required if data.get(field) in (None, "")]
    if missing:
        return _error(f"Missing fields: {', '.join(missing)}", 400)

    raw_loc = data.get("loc")
    if not isinstance(raw_loc, (list, tuple)) or len(raw_loc) != 2:
        return _error("'loc' must be a [lon, lat] pair", 400)

    try:
        loc = (float(raw_loc[0]), float(raw_loc[1]))
    except Exception:
        return _error("'loc' must contain numeric longitude and latitude", 400)

    cid = str(data.get("cid"))

    try:
        with _model_lock:
            if cid in _containers:
                return _error(f"Container '{cid}' already exists", 400)
            cont = Container(
                cid=cid,
                description=str(data.get("description")),
                type=str(data.get("type")),
                loc=loc,
            )
            _containers[cid] = cont
            snapshot = _serialize_container(cont)
    except Exception as exc:
        return _error(str(exc), 400)

    return _success(snapshot, 201)


@app.route("/containers", methods=["GET"])
def list_containers():
    with _model_lock:
        payload = [_serialize_container(cont) for cont in _containers.values()]
    return _success(payload)


@app.route("/containers/<cid>", methods=["GET"])
def get_container(cid: str):
    with _model_lock:
        cont = _containers.get(cid)
        if cont is None:
            return _error(f"Container '{cid}' not found", 404)
        snapshot = _serialize_container(cont)
    return _success(snapshot)


@app.route("/containers/<cid>", methods=["PUT"])
def update_container(cid: str):
    data = request.get_json(silent=True) or {}
    with _model_lock:
        cont = _containers.get(cid)
        if cont is None:
            return _error(f"Container '{cid}' not found", 404)

        # Handle description/type updates
        updates: Dict[str, Any] = {}
        for key in ("description", "type"):
            if key in data:
                updates[key] = data[key]

        try:
            if updates:
                cont.update(**updates)
        except Exception as exc:
            return _error(str(exc), 400)

        # Handle location change if provided
        if "loc" in data:
            loc_value = data.get("loc")
            if not isinstance(loc_value, (list, tuple)) or len(loc_value) != 2:
                return _error("'loc' must be a [lon, lat] pair", 400)
            try:
                cont.setlocation(float(loc_value[0]), float(loc_value[1]))
            except Exception as exc:
                return _error(str(exc), 400)

        snapshot = _serialize_container(cont)
    return _success(snapshot)


@app.route("/containers/<cid>", methods=["DELETE"])
def delete_container(cid: str):
    with _model_lock:
        cont = _containers.get(cid)
        if cont is None:
            return _error(f"Container '{cid}' not found", 404)
        try:
            cont.delete()
        except Exception as exc:
            return _error(str(exc), 400)
        _containers.pop(cid, None)
    return _success({"cid": cid})


@app.route("/containers/<cid>/items", methods=["GET"])
def list_container_items(cid: str):
    with _model_lock:
        cont = _containers.get(cid)
        if cont is None:
            return _error(f"Container '{cid}' not found", 404)
        items = [_serialize_item(item) for item in getattr(cont, "_items", set())]
    return _success(items)


@app.route("/containers/<cid>/items", methods=["POST"])
def load_items(cid: str):
    data = request.get_json(silent=True) or {}
    items = data.get("items")
    if not isinstance(items, list) or not items:
        return _error("Provide 'items' as a non-empty list of item ids", 400)

    loaded: List[str] = []
    with _model_lock:
        cont = _containers.get(cid)
        if cont is None:
            return _error(f"Container '{cid}' not found", 404)

        for item_id in items:
            try:
                item = _directory.get(str(item_id))
            except KeyError:
                return _error(f"Item '{item_id}' not found", 404)
            try:
                cont.load([item])
            except Exception as exc:
                return _error(str(exc), 400)
            loaded.append(str(item_id))

    return _success({"cid": cid, "loaded": loaded})


@app.route("/containers/<cid>/items/<item_id>", methods=["DELETE"])
def unload_item(cid: str, item_id: str):
    with _model_lock:
        cont = _containers.get(cid)
        if cont is None:
            return _error(f"Container '{cid}' not found", 404)
        try:
            item = _directory.get(item_id)
        except KeyError:
            return _error(f"Item '{item_id}' not found", 404)

        if item not in getattr(cont, "_items", set()):
            return _error(f"Item '{item_id}' is not in container '{cid}'", 400)

        try:
            cont.unload([item])
        except Exception as exc:
            return _error(str(exc), 400)

    return _success({"cid": cid, "unloaded": item_id})


# ----------------------------- Status endpoint ---------------------------- #

@app.route("/status/items", methods=["POST", "GET"])
def item_status():
    # GET returns all items; POST allows specifying a list and an optional view rectangle
    if request.method == "GET":
        item_ids = None
        view = None
    else:
        data = request.get_json(silent=True) or {}
        item_ids = data.get("items")
        view = data.get("view")

    with _model_lock:
        available_ids = list(_directory._items.keys())
        ids_to_use = available_ids if not item_ids else [str(i) for i in item_ids]

        # Validate IDs
        for iid in ids_to_use:
            if iid not in _directory._items:
                return _error(f"Item '{iid}' not found", 404)

        tracker = Tracker(
            tid=f"TMP{next(_tracker_seq):06d}",
            description="stat request",
            owner="api",
        )
        tracker.addItem([_directory._items[iid] for iid in ids_to_use])

        if view:
            try:
                tracker.setView(
                    float(view["top"]),
                    float(view["left"]),
                    float(view["bottom"]),
                    float(view["right"]),
                )
            except Exception as exc:
                tracker.delete()
                return _error(f"Invalid view rectangle: {exc}", 400)

        stats = tracker.getStatlist()
        tracker.delete()

    return _success(stats)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=False)
