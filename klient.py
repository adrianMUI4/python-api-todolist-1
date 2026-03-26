import tkinter as tk
from tkinter import ttk, messagebox
import requests

# --- KONFIGURASJON ---
BASE_URL = "http://127.0.0.1:8000"

class AdvancedNoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Notatsystem v2.0 - Oversikt")
        self.root.geometry("900x600")
        
        self.style = ttk.Style()
        self.style.theme_use('clam') 

        self.setup_ui()
        self.refresh_data()

    def setup_ui(self):
        # --- Venstre side: Inntasting ---
        left_frame = ttk.Frame(self.root, padding="20")
        left_frame.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(left_frame, text="Nytt Notat", font=('Arial', 16, 'bold')).pack(pady=10)
        
        ttk.Label(left_frame, text="Tittel:").pack(anchor=tk.W)
        self.ent_title = ttk.Entry(left_frame, width=35)
        self.ent_title.pack(fill=tk.X, pady=5)

        ttk.Label(left_frame, text="Innhold:").pack(anchor=tk.W)
        self.txt_content = tk.Text(left_frame, height=12, width=35, font=('Arial', 10))
        self.txt_content.pack(fill=tk.BOTH, expand=True, pady=5)

        ttk.Button(left_frame, text="Lagre i SQLite", command=self.save_note).pack(fill=tk.X, pady=10)

        # --- Høyre side: Full oversikt ---
        right_frame = ttk.Frame(self.root, padding="20")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        ttk.Label(right_frame, text="Lagrede Notater (Full oversikt)", font=('Arial', 16, 'bold')).pack(pady=10)

        # Tabell som viser både ID, Tittel og Innhold direkte
        self.tree = ttk.Treeview(right_frame, columns=("ID", "Tittel", "Innhold"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Tittel", text="Tittel")
        self.tree.heading("Innhold", text="Innhold")
        
        self.tree.column("ID", width=40, anchor=tk.CENTER)
        self.tree.column("Tittel", width=150)
        self.tree.column("Innhold", width=350) # Stor kolonne for å se teksten
        
        self.tree.pack(fill=tk.BOTH, expand=True)

        ttk.Button(right_frame, text="Oppdater liste", command=self.refresh_data).pack(pady=15)

    def save_note(self):
        payload = {
            "title": self.ent_title.get(),
            "text": self.txt_content.get("1.0", tk.END).strip()
        }
        
        if not payload["title"] or not payload["text"]:
            messagebox.showwarning("Mangler data", "Fyll ut begge felt!")
            return

        try:
            r = requests.post(f"{BASE_URL}/notat", json=payload)
            if r.status_code == 200:
                self.ent_title.delete(0, tk.END)
                self.txt_content.delete("1.0", tk.END)
                self.refresh_data()
        except:
            messagebox.showerror("Feil", "Er serveren startet?")

    def refresh_data(self):
        """Henter data og fyller tabellen med tittel OG innhold"""
        try:
            for i in self.tree.get_children():
                self.tree.delete(i)
                
            r = requests.get(f"{BASE_URL}/notat")
            if r.status_code == 200:
                notater = r.json()
                for n in notater:
                    # Legger inn alt i tabellen: ID, Tittel og Tekst
                    self.tree.insert("", tk.END, values=(
                        n.get('id'), 
                        n.get('title'), 
                        n.get('text')
                    ))
        except:
            pass 

if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedNoteApp(root)
    root.mainloop()