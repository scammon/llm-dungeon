"""FastAPI routes for the web client.

The client is a thin SPA: it lists/creates/deletes saves, fetches a save's
current state snapshot, and posts one action at a time. Every response to a
state/action call is the full engine snapshot the UI renders.

`/action/stream` is the same thing over Server-Sent Events: narrator text is
forwarded token-by-token while the action runs, then the final snapshot
arrives as a `done` event. The UI uses it for dialogue-heavy actions.
"""
import json
import queue
import threading

from typing import Optional, Union

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from backend import db, store
from backend.db import DuplicateName

router = APIRouter(prefix="/api")

# Action types whose narrator output is worth streaming.
STREAM_TYPES = ("talk", "freeform", "examine")


class CreateSave(BaseModel):
    name: str


class Action(BaseModel):
    type: str
    n: Optional[int] = None
    spell: Optional[str] = None
    stat: Optional[str] = None
    arg: Optional[str] = None
    slot: Optional[str] = None
    text: Optional[str] = None
    room: Optional[Union[int, str]] = None
    npc: Optional[str] = None


@router.get("/saves")
def list_saves():
    return [row.summary() for row in db.get_store().list()]


@router.post("/saves")
def create_save(body: CreateSave):
    name = (body.name or "").strip()
    if not name:
        raise HTTPException(400, "A save name is required.")
    if len(name) > 40:
        raise HTTPException(400, "Save name is too long (max 40).")
    try:
        row = db.get_store().create(name)
    except DuplicateName as e:
        raise HTTPException(409, str(e))
    return row.summary()


@router.delete("/saves/{save_id}")
def delete_save(save_id: str):
    store.drop(save_id)
    if not db.get_store().delete(save_id):
        raise HTTPException(404, "Save not found.")
    return {"ok": True}


@router.get("/saves/{save_id}/state")
def get_state(save_id: str):
    with store.lock_for(save_id):
        eng = store.get_engine(save_id)
        if eng is None:
            raise HTTPException(404, "Save not found.")
        return eng.snapshot()


@router.post("/saves/{save_id}/action")
def do_action(save_id: str, body: Action):
    with store.lock_for(save_id):
        eng = store.get_engine(save_id)
        if eng is None:
            raise HTTPException(404, "Save not found.")
        snap = eng.act(body.model_dump(exclude_none=True))
        store.persist(save_id, eng)
        return snap


@router.post("/saves/{save_id}/action/stream")
def do_action_stream(save_id: str, body: Action):
    """Same as /action, but streams narrator text as SSE events:

        data: {"type": "chunk", "text": "..."}   (zero or more)
        data: {"type": "done", "snapshot": {...}}
        data: {"type": "error", "text": "..."}

    The engine runs on a worker thread (holding the per-save lock) so this
    generator can forward tokens while the LLM call is in flight.
    """
    action = body.model_dump(exclude_none=True)

    def gen():
        q = queue.Queue()
        result = {}

        def run():
            with store.lock_for(save_id):
                try:
                    eng = store.get_engine(save_id)
                    if eng is None:
                        result["error"] = "Save not found."
                        return
                    snap = eng.act(action, on_text=lambda t: q.put(("chunk", t)))
                    store.persist(save_id, eng)
                    result["snap"] = snap
                except Exception as e:  # surfaced as an error event
                    result["error"] = str(e)
                finally:
                    q.put(("done", None))

        th = threading.Thread(target=run, daemon=True)
        th.start()
        while True:
            kind, payload = q.get()
            if kind == "chunk":
                yield f"data: {json.dumps({'type': 'chunk', 'text': payload})}\n\n"
            else:
                break
        th.join()
        if "error" in result:
            yield f"data: {json.dumps({'type': 'error', 'text': result['error']})}\n\n"
        else:
            yield f"data: {json.dumps({'type': 'done', 'snapshot': result['snap']})}\n\n"

    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
