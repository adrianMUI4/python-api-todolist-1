import tkinter as tk
from tkinter import ttk, messagebox
import requests

# --- KONFIGURASJON ---
BASE_URL = "http://127.0.0.1:8000"

class AdvancedNoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TodoSystem v2.0 - Oversikt")
        self.root.geometry("900x600")

        self.style = ttk.Style()
        self.style.theme_use('clam')

        self.setup_ui()
        self.refresh_data()

    def setup_ui(self):
        # --- Venstre side: Inntasting ---
        left_frame = ttk.Frame(self.root, padding="20")
        left_frame.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(left_frame, text="Ny Todo-liste", font=("Arial", 16, "bold")).pack(pady=10)

        ttk.Label(left_frame, text="Tittel:").pack(anchor=tk.W)
        self.ent_title = ttk.Entry(left_frame, width=35)
        self.ent_title.pack(fill=tk.X, pady=5)

        ttk.Label(left_frame, text="Oppgaver (en per linje):").pack(anchor=tk.W)
        self.txt_content = tk.Text(left_frame, height=12, width=35, font=("Arial", 10))
        self.txt_content.pack(fill=tk.BOTH, expand=True)

        ttk.Button(left_frame, text="Lagre Todo-liste", command=self.save_note).pack(fill=tk.X, pady=10)
        
        ttk.Label(left_frame, text="Tips:\n1. Skriv [x] for å fullføre.\n2. Dobbelklikk rad for å åpne.", 
                  font=("Arial", 8), foreground="gray", justify=tk.LEFT).pack(pady=5)

        # --- Høyre side: Full oversikt ---
        right_frame = ttk.Frame(self.root, padding="20")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        ttk.Label(right_frame, text="Lagrede Lister", font=("Arial", 16, "bold")).pack(pady=10)

        self.tree = ttk.Treeview(right_frame, columns=("ID", "Tittel", "Status"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Tittel", text="Tittel")
        self.tree.heading("Status", text="Status")

        self.tree.column("ID", width=40, anchor=tk.CENTER)
        self.tree.column("Tittel", width=150)
        self.tree.column("Status", width=200)

        self.tree.pack(fill=tk.BOTH, expand=True)

        # BINDING: Dobbeltklikk for å åpne
        self.tree.bind("<Double-1>", self.open_note)

        ttk.Button(right_frame, text="Oppdater liste", command=self.refresh_data).pack(pady=15)

    def save_note(self):
        """Tolker tekstfeltet og sender oppdatert liste til serveren"""
        raw_text = self.txt_content.get("1.0", tk.END).strip()
        lines = raw_text.split('\n')
        
        tasks = []
        for line in lines:
            clean_line = line.strip()
            if clean_line:
                # Sjekker om linjen starter med [x] eller [X]
                is_done = clean_line.lower().startswith("[x]")
                
                # Vasker teksten for merker så vi lagrer kun selve oppgaven
                task_text = clean_line.replace("[ ] ", "").replace("[x] ", "").replace("[X] ", "")
                
                tasks.append({"text": task_text, "done": is_done})

        payload = {
            "title": self.ent_title.get(),
            "tasks": tasks
        }

        if not payload["title"] or not payload["tasks"]:
            messagebox.showwarning("Mangler data", "Fyll ut tittel og oppgaver!")
            return

        try:
            r = requests.post(f"{BASE_URL}/notat", json=payload)
            if r.status_code in [200, 201]:
                self.ent_title.delete(0, tk.END)
                self.txt_content.delete("1.0", tk.END)
                self.refresh_data()
            else:
                messagebox.showerror("Feil", f"Serverfeil: {r.status_code}")
        except:
            messagebox.showerror("Feil", "Serveren svarer ikke!")

    def refresh_data(self):
        """Henter data og oppdaterer tabellen"""
        try:
            for i in self.tree.get_children():
                self.tree.delete(i)

            r = requests.get(f"{BASE_URL}/notat")
            if r.status_code == 200:
                for n in r.json():
                    t_list = n.get('tasks', [])
                    total = len(t_list)
                    done = sum(1 for t in t_list if t.get('done'))
                    
                    self.tree.insert("", tk.END, values=(
                        n.get('id'),
                        n.get('title'),
                        f"{done}/{total} fullført"
                    ))
        except:
            pass

    def open_note(self, event):
        """Henter detaljer når brukeren dobbeltklikker på en rad"""
        selected = self.tree.selection()
        if not selected: return
        
        note_id = self.tree.item(selected, 'values')[0]
        
        try:
            r = requests.get(f"{BASE_URL}/notat")
            if r.status_code == 200:
                valgt = next((n for n in r.json() if str(n['id']) == str(note_id)), None)
                if valgt:
                    self.ent_title.delete(0, tk.END)
                    self.ent_title.insert(0, valgt['title'])
                    
                    self.txt_content.delete("1.0", tk.END)
                    content = ""
                    for t in valgt['tasks']:
                        box = "[X] " if t.get('done') else "[ ] "
                        content += f"{box}{t.get('text')}\n"
                    self.txt_content.insert(tk.END, content.strip())
        except:
            messagebox.showerror("Feil", "Kunne ikke hente listen.")

if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedNoteApp(root)
    root.mainloop()
