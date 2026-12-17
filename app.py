"""rexly - a regular expression tester with live highlighting and substitution preview."""
import json
import os
import re
import tkinter as tk
from tkinter import ttk

FLAGS = (("Ignore case", re.IGNORECASE), ("Multiline", re.MULTILINE), ("Dot matches newline", re.DOTALL),
         ("Verbose", re.VERBOSE), ("ASCII", re.ASCII))
MAX_MATCHES = 500
GROUP_COLOURS = ("#9be7a6", "#8fd3f4", "#f9c784", "#e7a6f0", "#f4a6a6", "#d4d98f")


def config_dir(name="rexly"):
    """Return (and create) the per-user settings directory for this app."""
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, name)
    os.makedirs(path, exist_ok=True)
    return path


def combine_flags(checked):
    """OR together the re flags for every True entry in `checked` (same order as FLAGS)."""
    value = 0
    for (_, flag), on in zip(FLAGS, checked):
        if on:
            value |= flag
    return value


def run_pattern(pattern, text, flags=0, limit=MAX_MATCHES):
    """Return (matches, error). Each match is a dict with span, text, groups (list of spans+text)."""
    if not pattern:
        return [], None
    try:
        rx = re.compile(pattern, flags)
    except re.error as exc:
        return [], "Pattern error: %s" % exc
    found = []
    for m in rx.finditer(text):
        groups = []
        for i in range(1, (rx.groups or 0) + 1):
            groups.append({"index": i, "name": next((n for n, k in rx.groupindex.items() if k == i), ""),
                           "span": m.span(i), "text": m.group(i)})
        found.append({"span": m.span(), "text": m.group(0), "groups": groups})
        if len(found) >= limit:
            break
    return found, None


def substitute(pattern, repl, text, flags=0):
    """Return (result, count, error) for re.subn."""
    try:
        result, count = re.subn(pattern, repl, text, flags=flags)
        return result, count, None
    except (re.error, IndexError) as exc:
        return "", 0, "Substitution error: %s" % exc


class Rexly:
    def __init__(self, root):
        self.root = root
        root.title("rexly")
        root.geometry("860x640")
        self.store = os.path.join(config_dir(), "patterns.json")
        self.saved = self._load()
        self.pattern = tk.StringVar()
        self.repl = tk.StringVar()
        self.flags = [tk.BooleanVar() for _ in FLAGS]
        self.status = tk.StringVar(value="Type a pattern.")
        self._build()
        self.sample.insert("1.0", "Contact: ada@example.com, grace@example.org\nCall 555-0134 or 555-0199.")
        self.pattern.set(r"(\w+)@(\w+)\.(com|org)")
        self.update_all()

    def _build(self):
        top = ttk.Frame(self.root, padding=6)
        top.pack(fill="x")
        ttk.Label(top, text="Pattern").pack(side="left")
        ent = ttk.Entry(top, textvariable=self.pattern, font=("TkFixedFont", 11))
        ent.pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(top, text="Save", command=self.save_pattern).pack(side="left")
        self.saved_box = ttk.Combobox(top, state="readonly", width=24, values=self._labels())
        self.saved_box.pack(side="left", padx=4)
        self.saved_box.bind("<<ComboboxSelected>>", self.load_saved)
        ttk.Button(top, text="Delete", command=self.delete_saved).pack(side="left")
        flags = ttk.Frame(self.root, padding=(6, 0))
        flags.pack(fill="x")
        for (label, _), var in zip(FLAGS, self.flags):
            ttk.Checkbutton(flags, text=label, variable=var, command=self.update_all).pack(side="left", padx=4)
        ttk.Label(self.root, text="Sample text", padding=(6, 6, 0, 0)).pack(anchor="w")
        self.sample = tk.Text(self.root, height=9, wrap="word", font=("TkFixedFont", 11), undo=True)
        self.sample.pack(fill="both", expand=True, padx=6)
        self.sample.tag_configure("match", background="#fff2a8")
        for i, colour in enumerate(GROUP_COLOURS):
            self.sample.tag_configure("g%d" % i, background=colour)
            self.sample.tag_raise("g%d" % i)
        self.tree = ttk.Treeview(self.root, columns=("span", "value"), height=6)
        for col, text, w in (("#0", "Match / group", 150), ("span", "Span", 90), ("value", "Text", 400)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=w)
        self.tree.pack(fill="x", padx=6, pady=6)
        sub = ttk.Frame(self.root, padding=(6, 0))
        sub.pack(fill="x")
        ttk.Label(sub, text="Replace with").pack(side="left")
        ttk.Entry(sub, textvariable=self.repl).pack(side="left", fill="x", expand=True, padx=6)
        self.preview = tk.Text(self.root, height=4, wrap="word", state="disabled", background="#f4f4f4")
        self.preview.pack(fill="x", padx=6, pady=6)
        ttk.Label(self.root, textvariable=self.status, relief="sunken", anchor="w", padding=3).pack(fill="x")
        for var in (self.pattern, self.repl):
            var.trace_add("write", lambda *a: self.update_all())
        self.sample.bind("<KeyRelease>", lambda e: self.update_all())
        self.root.bind("<Control-s>", lambda e: self.save_pattern())
        self.root.bind("<Control-l>", lambda e: ent.focus_set())

    def current_flags(self):
        return combine_flags([v.get() for v in self.flags])

    def update_all(self):
        text = self.sample.get("1.0", "end-1c")
        pattern, flags = self.pattern.get(), self.current_flags()
        matches, error = run_pattern(pattern, text, flags)
        for tag in self.sample.tag_names():
            if tag == "match" or tag.startswith("g"):
                self.sample.tag_remove(tag, "1.0", "end")
        self.tree.delete(*self.tree.get_children())
        for n, m in enumerate(matches, 1):
            self._mark("match", m["span"])
            row = self.tree.insert("", "end", text="Match %d" % n, values=("%d-%d" % m["span"], m["text"]), open=True)
            for g in m["groups"]:
                label = "  group %d%s" % (g["index"], " (%s)" % g["name"] if g["name"] else "")
                if g["text"] is not None:
                    self._mark("g%d" % ((g["index"] - 1) % len(GROUP_COLOURS)), g["span"])
                self.tree.insert(row, "end", text=label, values=("%d-%d" % g["span"] if g["text"] is not None else "-",
                                                                   "(no match)" if g["text"] is None else g["text"]))
        self._show_replacement(pattern, text, flags, error)
        if error:
            self.status.set(error)
        elif pattern:
            capped = " (showing first %d)" % MAX_MATCHES if len(matches) >= MAX_MATCHES else ""
            self.status.set("%d match%s%s" % (len(matches), "" if len(matches) == 1 else "es", capped))

    def _mark(self, tag, span):
        self.sample.tag_add(tag, "1.0+%dc" % span[0], "1.0+%dc" % span[1])

    def _show_replacement(self, pattern, text, flags, error):
        out, note = "", ""
        if pattern and not error:
            out, count, err = substitute(pattern, self.repl.get(), text, flags)
            note = err or ""
        self.preview.config(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", note or out)
        self.preview.config(state="disabled")

    def _load(self):
        try:
            with open(self.store, encoding="utf-8") as fh:
                data = json.load(fh)
            return [d for d in data if isinstance(d, dict) and "pattern" in d]
        except (OSError, ValueError):
            return []

    def _labels(self):
        return [d["pattern"] for d in self.saved]

    def save_pattern(self):
        entry = {"pattern": self.pattern.get(), "flags": [v.get() for v in self.flags]}
        if not entry["pattern"] or any(d["pattern"] == entry["pattern"] for d in self.saved):
            return
        self.saved.append(entry)
        self._persist()

    def delete_saved(self):
        i = self.saved_box.current()
        if i >= 0:
            del self.saved[i]
            self.saved_box.set("")
            self._persist()

    def _persist(self):
        try:
            with open(self.store, "w", encoding="utf-8") as fh:
                json.dump(self.saved, fh, indent=1)
        except OSError:
            self.status.set("Could not write patterns.json.")
        self.saved_box.config(values=self._labels())

    def load_saved(self, _event=None):
        i = self.saved_box.current()
        if i >= 0:
            entry = self.saved[i]
            for var, on in zip(self.flags, entry.get("flags", [])):
                var.set(bool(on))
            self.pattern.set(entry["pattern"])


def main():
    root = tk.Tk()
    Rexly(root)
    root.mainloop()


if __name__ == "__main__":
    main()
