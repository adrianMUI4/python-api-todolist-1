from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI(title = "Sitat App")

def get_connection():
    return sqlite3.connect("database.db")

with get_connection() as conn:
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS notes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        text TEXT NOT NULL
    )
    """)
    conn.commit

class Task(BaseModel):
    text: str
    done: bool

class Notat(BaseModel):
    title: str
    tasks: list[Task]  

import json # Husk denne helt øverst!

@app.post("/notat")
def nytt_notat(data: Notat):
    with get_connection() as conn:
        cur = conn.cursor()
        # Vi lagrer data.tasks som en JSON-tekst
        tasks_json = json.dumps([task.dict() for task in data.tasks])
        cur.execute("INSERT INTO notes (title, text) VALUES (?,?)", (data.title, tasks_json))
        conn.commit()
    return {"message": "Lagret"}

@app.get("/notat")
def hent_notater():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, title, text FROM notes")
        rows = cur.fetchall()
        
        notater = []
        for r in rows:
            notater.append({
                "id": r[0],
                "title": r[1],
                "tasks": json.loads(r[2]) # Gjør tekst om til liste
            })
        return notater
    

@app.get("/notat/{note_id}")
def hent_notat(note_id:int):
     with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, title, text FROM notes WHERE id = ?", (note_id))
        row = cur.fetchone()
        return {"id": row[0], "title": row[1], "text": row[2]}
