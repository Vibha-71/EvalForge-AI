import json
import sqlite3
import os
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4
from .engine import CASES, evaluate_suite

DB = Path(os.getenv("EVALFORGE_DB", str(Path(__file__).resolve().parents[1] / "data" / "evalforge.db")))

def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=15)
    c.row_factory=sqlite3.Row
    return c

def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")

def init():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, created_at TEXT NOT NULL, version TEXT NOT NULL, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS conversations(id TEXT PRIMARY KEY, updated_at TEXT NOT NULL, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS prompts(id TEXT PRIMARY KEY, name TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        """)
        if not c.execute("SELECT 1 FROM metadata WHERE key='seeded'").fetchone():
            c.executemany("INSERT INTO cases VALUES (?,?)",[(x["id"],json.dumps(x)) for x in CASES])
            c.executemany("INSERT INTO prompts VALUES (?,?,?,?)",[
                ("P01","Grounded assistant","Use fictional records only; apply user filters and cite retrieved job IDs.",now()),
                ("P02","Strict tool policy","Always use the specific registered tool; preserve context constraints; never invent identifiers.",now())
            ])
            c.execute("INSERT INTO metadata VALUES ('seeded','1')")
            # Real, reproducible initial demo benchmark, not precomputed scores.
            for variant in ("baseline","guarded"):
                result={"id":uuid4().hex[:12],"created_at":now(),"initial_demo":True,**evaluate_suite(CASES,variant)}
                c.execute("INSERT INTO runs VALUES (?,?,?,?)",(result["id"],result["created_at"],variant,json.dumps(result)))

def cases():
    with connect() as c: return [json.loads(r[0]) for r in c.execute("SELECT payload FROM cases ORDER BY id")]
def save_case(data):
    with connect() as c: c.execute("INSERT OR REPLACE INTO cases VALUES (?,?)",(data["id"],json.dumps(data)))
def delete_case(id):
    with connect() as c: return c.execute("DELETE FROM cases WHERE id=?",(id,)).rowcount
def save_run(result):
    data={"id":uuid4().hex[:12],"created_at":now(),**result}
    with connect() as c: c.execute("INSERT INTO runs VALUES (?,?,?,?)",(data["id"],data["created_at"],data["version"],json.dumps(data)))
    return data
def runs():
    with connect() as c: return [json.loads(r[0]) for r in c.execute("SELECT payload FROM runs ORDER BY rowid DESC LIMIT 100")]
def run(id):
    with connect() as c:
        r=c.execute("SELECT payload FROM runs WHERE id=?",(id,)).fetchone()
    return json.loads(r[0]) if r else None
def conversation(id):
    with connect() as c:
        r=c.execute("SELECT payload FROM conversations WHERE id=?",(id,)).fetchone()
    return json.loads(r[0]) if r else {"id":id,"messages":[],"memory":{}}
def save_conversation(data):
    with connect() as c: c.execute("INSERT OR REPLACE INTO conversations VALUES (?,?,?)",(data["id"],now(),json.dumps(data)))
def conversations():
    with connect() as c: return [json.loads(r[0]) for r in c.execute("SELECT payload FROM conversations ORDER BY updated_at DESC LIMIT 50")]
def prompts():
    with connect() as c: return [dict(r) for r in c.execute("SELECT * FROM prompts ORDER BY rowid DESC")]
def save_prompt(name,content):
    data={"id":uuid4().hex[:8],"name":name,"content":content,"created_at":now()}
    with connect() as c: c.execute("INSERT INTO prompts VALUES (?,?,?,?)",tuple(data.values()))
    return data
