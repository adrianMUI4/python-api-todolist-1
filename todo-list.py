import tkinter as tk
import requests

API_URL = "http://localhost:3000"



def lag_notat():
    title = title_entry.get()
    content = content_entry.get()

    data = {
        "title": title,
        "content": content
    }

    requests.post(f"{API_URL}/notes", json=data)
    hent_notater()


def hent_notater():
    response = requests.get(f"{API_URL}/notes")
    notes = response.json()

    note_list.delete(0, tk.END)

    for note in notes:
        note_list.insert(tk.END, f"{note['title']}: {note['content']}")


def lag_todo():
    title = todo_title_entry.get()
    tasks_text = tasks_entry.get()

    tasks = []
    for t in tasks_text.split(","):
        tasks.append({
            "text": t.strip(),
            "done": False
        })

    data = {
        "title": title,
        "tasks": tasks
    }

    requests.post(f"{API_URL}/todos", json=data)
    hent_todos()


def hent_todos():
    response = requests.get(f"{API_URL}/todos")
    todos = response.json()

    todo_list.delete(0, tk.END)

    for todo in todos:
        tekst = todo["title"] + ": "
        tekst += ", ".join([t["text"] for t in todo["tasks"]])
        todo_list.insert(tk.END, tekst)




root = tk.Tk()
root.title("Notatapp")


tk.Label(root, text="Notater").pack()

title_entry = tk.Entry(root)
title_entry.pack()
title_entry.insert(0, "Tittel")

content_entry = tk.Entry(root)
content_entry.pack()
content_entry.insert(0, "Innhold")

tk.Button(root, text="Lag notat", command=lag_notat).pack()
tk.Button(root, text="Hent notater", command=hent_notater).pack()

note_list = tk.Listbox(root, width=50)
note_list.pack()

# TODO 
tk.Label(root, text="Todo-lister").pack()

todo_title_entry = tk.Entry(root)
todo_title_entry.pack()
todo_title_entry.insert(0, "Tittel")

tasks_entry = tk.Entry(root)
tasks_entry.pack()
tasks_entry.insert(0, "Oppgaver (separert med ,)")

tk.Button(root, text="Lag todo", command=lag_todo).pack()
tk.Button(root, text="Hent todos", command=hent_todos).pack()

todo_list = tk.Listbox(root, width=50)
todo_list.pack()

root.mainloop()