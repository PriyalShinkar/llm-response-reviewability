
import sqlite3
from pathlib import Path

markers = {
    "Prompt A": "PILOT_PROMPT_A",
    "Prompt B": "PILOT_PROMPT_B",
    "First response": "chatcmpl-667f64b09b4a",
    "Second response": "chatcmpl-17e2f7f1a7dc"
}


def quote(name):
    return '"' + name.replace('"', '""') + '"'


for filename in ["baseline.db", "after.db"]:
    path = Path(filename).resolve()

    if not path.exists():
        print(f"Missing file: {filename}")
        continue

    print(f"\n===== {filename} =====")

    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)

    tables = db.execute("""
        SELECT name FROM sqlite_master
        WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
    """).fetchall()

    for label, marker in markers.items():
        print(f"\n{label}:")
        found = False

        for (table,) in tables:
            columns = db.execute(
                f"PRAGMA table_info({quote(table)})"
            ).fetchall()

            for column in columns:
                name = column[1]
                count = db.execute(
                    f"SELECT COUNT(*) FROM {quote(table)} "
                    f"WHERE instr(CAST({quote(name)} AS TEXT), ?) > 0",
                    (marker,)
                ).fetchone()[0]

                if count:
                    print(f"  {table}.{name}: {count} matching row(s)")
                    found = True

        if not found:
            print("  Not found in searchable database fields")

    db.close()
