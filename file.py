import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "contacts.json")

# ── Data layer ──────────────────────────────────────────────────────────────

def load_contacts():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_contacts(contacts):
    with open(DATA_FILE, "w") as f:
        json.dump(contacts, f, indent=2)

# ── Colour helpers ───────────────────────────────────────────────────────────

AVATAR_COLORS = [
    ("#C8C4F0", "#3C3489"), ("#9FE1CB", "#085041"),
    ("#F5C4B3", "#712B13"), ("#B5D4F4", "#0C447C"),
    ("#F4C0D1", "#72243E"), ("#C0DD97", "#27500A"),
    ("#FAC775", "#633806"), ("#F7C1C1", "#791F1F"),
]

def avatar_colors(name):
    idx = ord(name[0].upper()) % len(AVATAR_COLORS) if name else 0
    return AVATAR_COLORS[idx]

def initials(name):
    parts = name.strip().split()
    return (parts[0][0] + (parts[1][0] if len(parts) > 1 else "")).upper()

# ── Contact dialog (Add / Edit) ──────────────────────────────────────────────

class ContactDialog(tk.Toplevel):
    def __init__(self, parent, title, contact=None):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.grab_set()
        self.result = None

        fields = [("Full name *", "name"), ("Phone number *", "phone"),
                  ("Email address", "email"), ("Address", "address")]
        self.vars = {}

        tk.Label(self, text=title, font=("Helvetica", 14, "bold"),
                 pady=10).grid(row=0, column=0, columnspan=2, padx=20, sticky="w")

        for i, (label, key) in enumerate(fields, start=1):
            tk.Label(self, text=label, anchor="w",
                     font=("Helvetica", 10)).grid(row=i, column=0, padx=(20, 8),
                                                  pady=4, sticky="w")
            var = tk.StringVar(value=contact.get(key, "") if contact else "")
            entry = tk.Entry(self, textvariable=var, width=32,
                             font=("Helvetica", 11))
            entry.grid(row=i, column=1, padx=(0, 20), pady=4, sticky="ew")
            self.vars[key] = var
            if i == 1:
                entry.focus_set()

        # Buttons
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=len(fields)+1, column=0, columnspan=2,
                       padx=20, pady=(10, 16), sticky="e")
        tk.Button(btn_frame, text="Cancel", width=10,
                  command=self.destroy).pack(side="right", padx=(6, 0))
        tk.Button(btn_frame, text="Save", width=10, bg="#534AB7", fg="white",
                  activebackground="#3C3489", activeforeground="white",
                  relief="flat", command=self._save).pack(side="right")

        self.columnconfigure(1, weight=1)
        self.bind("<Return>", lambda e: self._save())
        self.bind("<Escape>", lambda e: self.destroy())

    def _save(self):
        name = self.vars["name"].get().strip()
        phone = self.vars["phone"].get().strip()
        if not name or not phone:
            messagebox.showwarning("Required fields", "Name and phone are required.",
                                   parent=self)
            return
        self.result = {k: v.get().strip() for k, v in self.vars.items()}
        self.destroy()

# ── Detail view dialog ───────────────────────────────────────────────────────

class DetailDialog(tk.Toplevel):
    def __init__(self, parent, contact, on_edit):
        super().__init__(parent)
        self.title("Contact details")
        self.resizable(False, False)
        self.grab_set()

        # Avatar
        bg, fg = avatar_colors(contact["name"])
        av = tk.Label(self, text=initials(contact["name"]), bg=bg, fg=fg,
                      font=("Helvetica", 18, "bold"), width=3, height=1,
                      relief="flat")
        av.grid(row=0, column=0, padx=(20, 10), pady=(18, 4), sticky="n")

        tk.Label(self, text=contact["name"], font=("Helvetica", 14, "bold"),
                 anchor="w").grid(row=0, column=1, padx=(0, 20), pady=(18, 4),
                                  sticky="w")

        rows = [("📞  Phone", contact.get("phone") or "—"),
                ("✉  Email",  contact.get("email") or "—"),
                ("📍  Address", contact.get("address") or "—")]
        for i, (lbl, val) in enumerate(rows, start=1):
            tk.Label(self, text=lbl, font=("Helvetica", 10),
                     fg="#555", anchor="w").grid(row=i, column=0, padx=(20, 8),
                                                  pady=3, sticky="w")
            tk.Label(self, text=val, font=("Helvetica", 11),
                     anchor="w", wraplength=220, justify="left").grid(
                row=i, column=1, padx=(0, 20), pady=3, sticky="w")

        btn_frame = tk.Frame(self)
        btn_frame.grid(row=len(rows)+1, column=0, columnspan=2,
                       padx=20, pady=(10, 16), sticky="e")
        tk.Button(btn_frame, text="Close", width=10,
                  command=self.destroy).pack(side="right", padx=(6, 0))
        tk.Button(btn_frame, text="Edit", width=10, bg="#534AB7", fg="white",
                  activebackground="#3C3489", activeforeground="white",
                  relief="flat", command=lambda: (self.destroy(), on_edit())).pack(side="right")

        self.bind("<Escape>", lambda e: self.destroy())

# ── Delete confirmation ──────────────────────────────────────────────────────

def confirm_delete(parent, name):
    return messagebox.askyesno(
        "Delete contact",
        f"Remove \"{name}\" from your contacts?\nThis cannot be undone.",
        parent=parent)

# ── Main application window ──────────────────────────────────────────────────

class ContactManagerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Contact Manager")
        self.geometry("580x520")
        self.minsize(480, 400)
        self.configure(bg="#F5F5F3")

        self.contacts = load_contacts()
        self._build_ui()
        self._refresh_list()

    # ── UI construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg="#534AB7", padx=16, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="📒  Contacts", font=("Helvetica", 16, "bold"),
                 bg="#534AB7", fg="white").pack(side="left")
        tk.Button(header, text="+ Add Contact", font=("Helvetica", 10),
                  bg="#EEEDFE", fg="#3C3489", activebackground="#C8C4F0",
                  relief="flat", padx=10, pady=4,
                  command=self._open_add).pack(side="right")

        # Search bar
        search_frame = tk.Frame(self, bg="#F5F5F3", pady=10, padx=12)
        search_frame.pack(fill="x")
        tk.Label(search_frame, text="🔍", bg="#F5F5F3",
                 font=("Helvetica", 12)).pack(side="left", padx=(0, 6))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_list())
        tk.Entry(search_frame, textvariable=self.search_var,
                 font=("Helvetica", 11), relief="flat",
                 bg="white", bd=1).pack(side="left", fill="x", expand=True,
                                        ipady=5, padx=(0, 4))
        tk.Button(search_frame, text="✕", relief="flat", bg="#F5F5F3",
                  font=("Helvetica", 10), fg="#888",
                  command=lambda: self.search_var.set("")).pack(side="left")

        # Contact list
        list_frame = tk.Frame(self, bg="#F5F5F3")
        list_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.count_label = tk.Label(list_frame, text="", font=("Helvetica", 9),
                                    fg="#888", bg="#F5F5F3", anchor="w")
        self.count_label.pack(fill="x", pady=(0, 4))

        # Scrollable canvas
        self.canvas = tk.Canvas(list_frame, bg="#F5F5F3", highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical",
                                  command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.list_inner = tk.Frame(self.canvas, bg="#F5F5F3")
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.list_inner, anchor="nw")

        self.list_inner.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_inner_configure(self, e):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, e):
        self.canvas.itemconfig(self.canvas_window, width=e.width)

    def _on_mousewheel(self, e):
        self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")

    # ── List rendering ───────────────────────────────────────────────────────

    def _refresh_list(self):
        q = self.search_var.get().lower()
        filtered = [c for c in self.contacts
                    if q in c["name"].lower() or q in c.get("phone", "").lower()]
        filtered.sort(key=lambda c: c["name"].lower())

        total = len(self.contacts)
        shown = len(filtered)
        self.count_label.config(
            text=f"{shown} of {total} contact{'s' if total != 1 else ''}" if q
            else f"{total} contact{'s' if total != 1 else ''}")

        for w in self.list_inner.winfo_children():
            w.destroy()

        if not filtered:
            msg = "No contacts match your search." if q else "No contacts yet.\nClick '+ Add Contact' to get started."
            tk.Label(self.list_inner, text=msg, font=("Helvetica", 11),
                     fg="#999", bg="#F5F5F3", justify="center").pack(
                pady=40)
            return

        for contact in filtered:
            self._build_card(contact)

    def _build_card(self, contact):
        bg_color, fg_color = avatar_colors(contact["name"])

        card = tk.Frame(self.list_inner, bg="white", relief="flat",
                        highlightbackground="#E0E0DC", highlightthickness=1)
        card.pack(fill="x", pady=3, padx=1)

        inner = tk.Frame(card, bg="white", padx=10, pady=8)
        inner.pack(fill="x")

        # Avatar
        av = tk.Label(inner, text=initials(contact["name"]), bg=bg_color,
                      fg=fg_color, font=("Helvetica", 12, "bold"),
                      width=3, height=1)
        av.pack(side="left", padx=(0, 10))

        # Info
        info = tk.Frame(inner, bg="white")
        info.pack(side="left", fill="x", expand=True)
        tk.Label(info, text=contact["name"], font=("Helvetica", 12, "bold"),
                 bg="white", anchor="w").pack(fill="x")
        tk.Label(info, text=contact.get("phone", ""),
                 font=("Helvetica", 10), fg="#666", bg="white",
                 anchor="w").pack(fill="x")

        # Action buttons
        actions = tk.Frame(inner, bg="white")
        actions.pack(side="right")

        def make_btn(text, color, cmd, fg="white"):
            return tk.Button(actions, text=text, font=("Helvetica", 9),
                             bg=color, fg=fg, relief="flat", padx=8, pady=3,
                             activebackground=color, cursor="hand2",
                             command=cmd)

        make_btn("View", "#378ADD", lambda c=contact: self._open_detail(c)).pack(
            side="left", padx=2)
        make_btn("Edit", "#534AB7", lambda c=contact: self._open_edit(c)).pack(
            side="left", padx=2)
        make_btn("Delete", "#E24B4A", lambda c=contact: self._delete(c)).pack(
            side="left", padx=(2, 0))

    # ── CRUD operations ──────────────────────────────────────────────────────

    def _open_add(self):
        dlg = ContactDialog(self, "Add contact")
        self.wait_window(dlg)
        if dlg.result:
            self.contacts.append(dlg.result)
            save_contacts(self.contacts)
            self._refresh_list()

    def _open_edit(self, contact):
        dlg = ContactDialog(self, "Edit contact", contact)
        self.wait_window(dlg)
        if dlg.result:
            idx = self.contacts.index(contact)
            self.contacts[idx] = dlg.result
            save_contacts(self.contacts)
            self._refresh_list()

    def _open_detail(self, contact):
        DetailDialog(self, contact, on_edit=lambda c=contact: self._open_edit(c))

    def _delete(self, contact):
        if confirm_delete(self, contact["name"]):
            self.contacts.remove(contact)
            save_contacts(self.contacts)
            self._refresh_list()

# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = ContactManagerApp()
    app.mainloop()