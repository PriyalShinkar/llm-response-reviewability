
import sqlite3

db = sqlite3.connect("file:after.db?mode=ro", uri=True)
db.row_factory = sqlite3.Row

versions = {}

print("MODEL VERSION HISTORY")

for row in db.execute("SELECT * FROM model_history"):
    data = dict(row)
    snapshot = str(data.get("snapshot", ""))

    for label in ["PILOT_PROMPT_A", "PILOT_PROMPT_B"]:
        if label in snapshot:
            version = data.get("id")
            versions[label] = version

            print({
                "prompt": label,
                "version_id": version,
                "model_id": data.get("model_id"),
                "created_at": data.get("created_at")
            })

if len(versions) != 2 or not all(versions.values()):
    raise SystemExit("Could not find version IDs for both prompts")

print("\nRESPONSE RECORDS")

for row in db.execute("SELECT * FROM chat_message"):
    data = dict(row)
    content = str(data.get("content", ""))
    output = str(data.get("output", ""))

    for ref in [
        "chatcmpl-667f64b09b4a",
        "chatcmpl-17e2f7f1a7dc"
    ]:
        if ref in content or ref in output:
            links = [
                label for label, version in versions.items()
                if version and any(
                    str(version) in str(value)
                    for value in data.values()
                )
            ]

            print({
                "response": ref,
                "model_id": data.get("model_id"),
                "created_at": data.get("created_at"),
                "direct_version_reference": links
            })

db.close()
