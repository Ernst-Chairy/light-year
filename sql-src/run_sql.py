"""Local, read-only SQL practice. Python 3.8+ and SQLite 3.25+."""
from pathlib import Path
import sqlite3
import sys

DATASETS = {"rollout": "rollout.sql", "quarterly": "quarterly.sql", "market": "market.sql"}

def connect(dataset="rollout"):
    if sqlite3.sqlite_version_info < (3, 25, 0):
        raise RuntimeError("SQLite 3.25+ is needed for window functions.")
    if dataset not in DATASETS:
        raise ValueError("Choose rollout, quarterly or market.")
    db = sqlite3.connect(":memory:")
    db.executescript(Path(__file__).with_name(DATASETS[dataset]).read_text(encoding="utf-8"))
    db.execute("PRAGMA query_only = ON")
    allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}
    if hasattr(sqlite3, "SQLITE_RECURSIVE"):
        allowed.add(sqlite3.SQLITE_RECURSIVE)
    def authorizer(action, arg1, arg2, database, trigger):
        if action == sqlite3.SQLITE_FUNCTION and (arg2 or "").lower() in {"load_extension", "readfile", "writefile"}:
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY
    db.set_authorizer(authorizer)
    return db

def show(db, query):
    steps = 0
    def progress():
        nonlocal steps
        steps += 1
        return int(steps > 3000)
    db.set_progress_handler(progress, 1000)
    try:
        cursor = db.execute(query)
        if cursor.description is None:
            print("Use SELECT or WITH.")
            return
        rows = cursor.fetchmany(101)
        if len(rows) > 100:
            print("Showing first 100 rows.")
        print(" | ".join(x[0] for x in cursor.description))
        for row in rows[:100]:
            print(" | ".join("NULL" if item is None else str(item) for item in row))
        print(f"{min(len(rows),100)} row(s)")
    finally:
        db.set_progress_handler(None, 0)

def main():
    args = sys.argv[1:]
    if len(args) > 1 or (args and args[0] not in DATASETS):
        print("Usage: python run_sql.py [rollout|quarterly|market]", file=sys.stderr)
        return 2
    dataset = args[0] if args else "rollout"
    db = connect(dataset)
    print("Light-Year SQL practice (local, synthetic data, read-only)." if dataset == "rollout" else
          "Light-Year SQL practice (local, public reported quarterly data, read-only)." if dataset == "quarterly" else
          "Light-Year SQL practice (local, public WDI market data, read-only).")
    print("Paste one SELECT or WITH statement; end with ;. Type quit to exit.")
    buf = []
    try:
        while True:
            try:
                line = input("... " if buf else "sql> ")
            except EOFError:
                break
            if not buf and line.strip().lower() in {"quit", "exit"}:
                break
            if not buf and not line.strip():
                continue
            buf.append(line)
            query = "\n".join(buf)
            if sqlite3.complete_statement(query):
                try:
                    show(db, query)
                except sqlite3.Error as error:
                    print("SQL error:", error)
                buf.clear()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        db.close()

if __name__ == "__main__":
    raise SystemExit(main())
