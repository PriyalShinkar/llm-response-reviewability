
import json
import time
import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse

app = FastAPI()
MODEL = "reviewability-test-model"


@app.get("/v1/models")
def models():
    return {
        "object": "list",
        "data": [
            {"id": MODEL, "object": "model", "owned_by": "local"}
        ]
    }


@app.post("/v1/chat/completions")
async def chat(request: Request):
    payload = await request.json()
    response_id = "chatcmpl-" + uuid.uuid4().hex[:12]

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "response_id": response_id,
        "request": payload
    }

    with open("requests.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    reply = f"Test response. Reference: {response_id}"
    model = payload.get("model", MODEL)

    if payload.get("stream", False):
        async def events():
            for delta, finish in [
                ({"role": "assistant", "content": reply}, None),
                ({}, "stop")
            ]:
                chunk = {
                    "id": response_id,
                    "object": "chat.completion.chunk",
                    "created": int(time.time()),
                    "model": model,
                    "choices": [
                        {
                            "index": 0,
                            "delta": delta,
                            "finish_reason": finish
                        }
                    ]
                }
                yield "data: " + json.dumps(chunk) + "\n\n"

            yield "data: [DONE]\n\n"

        return StreamingResponse(
            events(), media_type="text/event-stream"
        )

    return {
        "id": response_id,
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": reply
                },
                "finish_reason": "stop"
            }
        ]
    }
