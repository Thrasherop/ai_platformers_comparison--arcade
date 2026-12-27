"""Pick a prompt, then a model's game, and play it. Start this with "Play Games.cmd".

Layout:  <prompt folder>/<game folder>/...
         <prompt folder>/Older versions/<game folder>/...
Game folders are named "TITLE (Model, reasoning level)" or "TITLE v2 (Model, ...)".
A game folder can hold several versions of a game, each in its own folder. They
then share the requirements.txt (and virtual environment) of the game folder.

A game is a folder with either
  main.py and requirements.txt   (Python; runs in its own virtual environment,
                                  because games need conflicting packages)
  project.godot                  (Godot; uses .godot-engine/godot.exe, or else
                                  the godot on the PATH)
Whatever a game needs is set up the first time it is played.

Notes are kept in notes.json next to this file. metadata.json says how each game
was made; its "zip" entries match the game folders' paths.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from tkinter import messagebox, ttk

ROOT = Path(__file__).resolve().parent
NOTES_FILE = ROOT / "notes.json"
METADATA_FILE = ROOT / "metadata.json"
OLDER = "Older versions"
GODOT = ROOT / ".godot-engine" / "godot.exe"  # replace this file to use a newer Godot
SKIP = {"venv", ".venv", "site-packages", "__pycache__", "node_modules", ".git", ".godot",
        "tools", "docs", "build", "releases"}  # the last four are for the arcade, not games
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
BIN = "Scripts/python.exe" if os.name == "nt" else "bin/python"


# ---------------------------------------------------------------- finding games

@dataclass
class Game:
    path: Path     # the folder holding main.py or project.godot
    name: str      # e.g. "SKYBOUND v2 (Astra 6.3, medium)"
    key: str       # identifies the game in notes.json
    title: str
    model: str
    detail: str    # what follows the model's name: reasoning level or date
    version: str
    top: Path      # the game folder; the same as path unless it holds a folder
    variant: str = ""    # e.g. "1 - first reply", if the game folder holds several
    older: bool = False

    @property
    def label(self):
        if self.variant:
            return f"{self.title}: {self.variant}"
        return self.title if self.older else f"{self.title}  v{self.version}"


def parse_name(name):
    """"SKYBOUND v2 (Astra 6.3, medium)" -> ("SKYBOUND", "Astra 6.3", "medium", "2")"""
    model, detail, version, rest = "Unknown model", "", "1", name
    found = re.search(r"\(([^()]+)\)", rest)
    if found:
        model, _, detail = (part.strip() for part in found[1].partition(","))
        rest = rest[:found.start()] + rest[found.end():]
    found = re.search(r"\bv(\d+(?:\.\d+)*)\b", rest, re.IGNORECASE)
    if found:
        version = found[1]
        rest = rest[:found.start()] + rest[found.end():]
    return " ".join(rest.split()) or name, model, detail, version


def natural(text):
    """Sort key that puts 2 before 10."""
    return [(0, int(part), "") if part.isdigit() else (1, 0, part)
            for part in re.split(r"(\d+)", text.lower()) if part]


def subfolders(folder):
    return sorted((d for d in folder.iterdir()
                   if d.is_dir() and d.name not in SKIP and not d.name.startswith(".")),
                  key=lambda d: natural(d.name))


def find_prompts(root=ROOT):
    return subfolders(root)


def requirements_file(folder):
    """The game's requirements.txt. One shared by several versions, a folder up, wins."""
    for place in (folder.parent, folder):
        if (place / "requirements.txt").exists():
            return place / "requirements.txt"
    return None


def find_games(prompt):
    tops = [(top, False) for top in subfolders(prompt) if top.name != OLDER]
    if (prompt / OLDER).is_dir():
        tops += [(top, True) for top in subfolders(prompt / OLDER)]
    games = []
    for top, older in tops:
        found = []
        for folder, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if d not in SKIP]
            if "project.godot" in files or ("main.py" in files and requirements_file(Path(folder))):
                found.append(Path(folder))
                dirs.clear()
        for path in found:
            # Zips often unpack to a folder inside a folder, so go by the outer name.
            several = len(found) > 1
            variant = path.name if several else ""
            key = path if several else top
            games.append(Game(path, f"{top.name}, {variant}" if several else top.name,
                              key.relative_to(prompt.parent).as_posix(),
                              *parse_name(top.name), top, variant, older))
    return sorted(games, key=lambda g: (g.older, natural(g.model), natural(g.title),
                                        natural(g.version), natural(g.detail), natural(g.variant)))


def description(game):
    """The first sentence of the game's README."""
    try:
        text = (game.path / "README.md").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    for block in text.split("\n\n"):
        if block.strip() and not block.lstrip().startswith("#"):
            return " ".join(block.split()).split(". ")[0].rstrip(".") + "."
    return ""


def load_metadata():
    """metadata.json as {game folder: [entries]}. Empty if missing or unreadable."""
    try:
        entries = json.loads(METADATA_FILE.read_text(encoding="utf-8"))["games"]
    except (OSError, ValueError, KeyError):
        return {}
    found = {}
    for entry in entries:
        if entry.get("zip"):
            found.setdefault(entry["zip"].removesuffix(".zip"), []).append(entry)
    return found


def metadata_for(game, metadata):
    entries = metadata.get(game.top.relative_to(ROOT).as_posix(), [])
    if len(entries) > 1:
        # One zip, several runs: "name (LM Studio)" goes with "3 - LM Studio (10.32 PM)".
        for entry in entries:
            source = re.search(r"\(([^()]+)\)", entry["name"])
            if source and source[1] in game.variant:
                return entry
        return {}
    return entries[0] if entries else {}


def how_made(entry):
    """One line on how the game was made, e.g. "Codex, Dec 26, 2026 · medium reasoning"."""
    if not entry:
        return ""
    parts = [entry["made_with"]]
    if entry.get("started"):
        parts.append(date.fromisoformat(entry["started"][:10]).strftime("%b %d, %Y").replace(" 0", " "))
    parts.append(f"reasoning: {entry.get('reasoning_setting') or 'not recorded'}")
    thinking = entry.get("thinking")
    seconds = thinking.get("working_seconds") if isinstance(thinking, dict) else None
    if seconds:
        hours, minutes = divmod(round(seconds / 60), 60)
        parts.append(f"worked {hours} h {minutes} min" if hours else f"worked {minutes} min")
    if entry.get("messages_total"):
        count = entry["messages_total"]
        parts.append(f"{count} message" + ("s" if count > 1 else ""))
    if entry.get("size"):
        parts.append(f"{entry['size']['code_lines']:,} lines of code")
    return "  \u00b7  ".join(parts)


def test_result(game, entry):
    """What is known about whether it works: from About.txt, or else metadata.json."""
    try:
        blocks = (game.top / "About.txt").read_text(encoding="utf-8").split("\n\n")
        return blocks[1].strip()
    except (OSError, IndexError):
        return entry.get("run_notes") or ""


# ---------------------------------------------------------------- notes

def load_notes():
    try:
        return json.loads(NOTES_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def save_note(key, text):
    # Re-read first, so a second launcher window's notes are not overwritten.
    notes = load_notes()
    if text.strip():
        notes[key] = text
    else:
        notes.pop(key, None)
    temporary = NOTES_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(notes, indent=2, ensure_ascii=False), encoding="utf-8")
    temporary.replace(NOTES_FILE)


# ---------------------------------------------------------------- running games

def run(command, cwd):
    return subprocess.run([str(c) for c in command], cwd=cwd, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace",
                          creationflags=NO_WINDOW)


def game_python(folder):
    """The Python in this folder's environment, or None if it still needs setting up."""
    for name in ("venv", ".venv"):
        env = folder / name
        if (env / BIN).exists() and not (env / ".incomplete").exists():
            return env / BIN
    return None


def set_up_python(folder):
    """Create an environment next to the requirements.txt in this folder.

    Raises RuntimeError with the output on failure.
    """
    env = folder / ".venv"
    env.mkdir(exist_ok=True)
    incomplete = env / ".incomplete"  # removed last, so an interrupted setup is retried
    incomplete.touch()
    # python.exe, not pythonw.exe, so that output can be captured
    base = Path(sys.executable)
    if base.name.lower() == "pythonw.exe":
        base = base.with_name("python.exe")
    for command in (
        [base, "-m", "venv", env],
        [env / BIN, "-m", "pip", "install", "--disable-pip-version-check", "-r", "requirements.txt"],
    ):
        result = run(command, folder)
        if result.returncode:
            raise RuntimeError(result.stdout)
    incomplete.unlink()
    return env / BIN


def prepare(game, report):
    """Do any first-time setup and return the command that starts the game."""
    folder = game.path
    if (folder / "project.godot").exists():
        godot = GODOT if GODOT.exists() else shutil.which("godot")
        if not godot:
            raise RuntimeError(f"Godot was not found. Put godot.exe at {GODOT}.")
        imported = folder / ".godot" / "launcher_imported"
        if not imported.exists():
            # Images and sounds must be imported before a project can run outside the editor.
            report(f"Importing {game.name} (first time only)...")
            result = run([godot, "--headless", "--path", folder, "--import"], folder)
            if result.returncode:
                raise RuntimeError(result.stdout or "Godot could not import the project.")
            imported.parent.mkdir(exist_ok=True)
            imported.touch()
        return [godot, "--path", folder]
    home = requirements_file(folder).parent
    python = game_python(home)
    if python is None:
        report(f"Setting up {game.name} (first time only)...")
        python = set_up_python(home)
    return [python, "main.py"]


# ---------------------------------------------------------------- window

HEADING = ("Segoe UI", 16, "bold")
READY = "Notes save automatically."


class Launcher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pick a game")
        self.geometry("1040x680")
        self.minsize(820, 520)
        ttk.Style(self).configure("Prompt.TButton", font=("Segoe UI", 13), padding=14)
        ttk.Style(self).configure("Treeview", rowheight=26, font=("Segoe UI", 10))
        self.status = tk.StringVar()
        self.page = None
        self.game = None      # the game whose notes are showing
        self.running = False
        self.autosave = None
        self.protocol("WM_DELETE_WINDOW", self.close)
        ttk.Label(self, textvariable=self.status, padding=(16, 8)).pack(side="bottom", fill="x")
        self.show_prompts()

    def new_page(self):
        if self.page:
            self.page.destroy()
        self.game = None
        self.page = ttk.Frame(self, padding=16)
        self.page.pack(fill="both", expand=True)
        return self.page

    # ---- page 1: prompts

    def show_prompts(self):
        if not self.flush_notes():
            return
        page = self.new_page()
        ttk.Label(page, text="Pick a prompt", font=HEADING).pack(anchor="w", pady=(0, 12))
        for prompt in find_prompts():
            count = len(find_games(prompt))
            games = "no games yet" if not count else "1 game" if count == 1 else f"{count} games"
            ttk.Button(page, text=f"{prompt.name}   ({games})", style="Prompt.TButton",
                       command=lambda p=prompt: self.show_games(p)).pack(fill="x", pady=5)
        if not self.running:
            self.status.set("")

    # ---- page 2: games

    def show_games(self, prompt):
        page = self.new_page()
        page.columnconfigure(1, weight=1)
        page.rowconfigure(1, weight=1)
        top = ttk.Frame(page)
        top.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        ttk.Button(top, text="< Prompts", command=self.show_prompts).pack(side="left")
        ttk.Label(top, text=prompt.name, font=HEADING).pack(side="left", padx=12)

        games = find_games(prompt)
        if not games:
            ttk.Label(page, text=f"No games yet. Unzip each model's game into:\n{prompt}\n\n"
                                 "Name each folder like  TITLE v2 (Model, reasoning level)").grid(
                row=1, column=0, columnspan=2, sticky="nw")
            return

        self.tree = ttk.Treeview(page, show="tree", selectmode="browse")
        self.tree.column("#0", width=350)
        self.tree.grid(row=1, column=0, sticky="ns", padx=(0, 16))
        self.detail = ttk.Frame(page)
        self.detail.grid(row=1, column=1, sticky="nsew")
        notes = self.read_notes()
        self.metadata = load_metadata()
        self.games = {}
        for game in games:
            parent = ""
            if game.older:
                parent = "older"
                if not self.tree.exists(parent):
                    self.tree.insert("", "end", parent, text=OLDER, open=False)
            model = f"model:{parent}:{game.model}"
            if not self.tree.exists(model):
                self.tree.insert(parent, "end", model, text=game.model, open=True)
            self.tree.insert(model, "end", game.key, text=self.row_text(game, game.key in notes))
            self.games[game.key] = game
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.selection_set(games[0].key)
        if not self.running:
            self.status.set(READY)

    @staticmethod
    def row_text(game, has_notes):
        # Versions of one game sit under its model, so the shared title is left out.
        name = game.variant or game.label
        if game.detail:
            name += f"  ({game.detail})"
        return name + ("   \u270e" if has_notes else "")

    def on_select(self, _event=None):
        selected = self.tree.selection()
        game = self.games.get(selected[0]) if selected else None
        if game is None or game is self.game:
            return  # a model heading, or the game already showing
        if not self.flush_notes():
            self.tree.selection_set(self.game.key)
            return
        self.show_detail(game)

    def show_detail(self, game):
        for child in self.detail.winfo_children():
            child.destroy()
        self.game = game
        self.detail.columnconfigure(0, weight=1)
        self.detail.rowconfigure(4, weight=1)
        entry = metadata_for(game, self.metadata)
        ttk.Label(self.detail, text=game.label, font=HEADING, wraplength=500).grid(sticky="w")
        ttk.Label(self.detail, text=f"by {game.model}" + (f" ({game.detail})" if game.detail else "")
                  ).grid(sticky="w")
        about = [description(game), test_result(game, entry), how_made(entry)]
        ttk.Label(self.detail, text="\n\n".join(filter(None, about)), wraplength=600).grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self.play_button = ttk.Button(self.detail, text="Play", command=lambda: self.play(game))
        self.play_button.grid(row=0, column=1, rowspan=2, ipadx=12, ipady=4)
        if self.running:
            self.play_button.state(["disabled"])
        ttk.Label(self.detail, text="Notes", font=("Segoe UI", 11, "bold")).grid(
            row=3, sticky="w", pady=(14, 4))
        box = ttk.Frame(self.detail)
        box.grid(row=4, column=0, columnspan=2, sticky="nsew")
        self.notes = tk.Text(box, wrap="word", undo=True, font=("Segoe UI", 10),
                             width=20, height=5, padx=8, pady=6)
        bar = ttk.Scrollbar(box, command=self.notes.yview)
        self.notes.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.notes.pack(side="left", fill="both", expand=True)
        self.notes.insert("1.0", self.read_notes().get(game.key, ""))
        self.notes.edit_reset()
        self.notes.edit_modified(False)
        self.notes.bind("<KeyRelease>", self.schedule_save)
        self.notes.bind("<<Modified>>", self.schedule_save)

    # ---- notes

    def read_notes(self):
        try:
            return load_notes()
        except (OSError, ValueError) as error:
            messagebox.showerror("Notes could not be read", f"{NOTES_FILE}\n\n{error}")
            return {}

    def schedule_save(self, _event=None):
        if not self.notes.edit_modified():
            return
        if self.autosave:
            self.after_cancel(self.autosave)
        self.autosave = self.after(600, self.flush_notes)

    def flush_notes(self):
        """Save the notes on screen if they changed. False if that failed."""
        if self.autosave:
            self.after_cancel(self.autosave)
            self.autosave = None
        if self.game is None or not self.notes.edit_modified():
            return True
        text = self.notes.get("1.0", "end-1c")
        try:
            save_note(self.game.key, text)
        except (OSError, ValueError) as error:
            messagebox.showerror("Notes were not saved", f"{NOTES_FILE}\n\n{error}")
            return False
        self.notes.edit_modified(False)
        self.tree.item(self.game.key, text=self.row_text(self.game, bool(text.strip())))
        return True

    def close(self):
        if self.flush_notes() or messagebox.askokcancel(
                "Close anyway?", "Your latest notes were not saved. Close and lose them?"):
            self.destroy()

    # ---- playing

    def set_running(self, running):
        self.running = running
        if self.game:
            self.play_button.state(["disabled" if running else "!disabled"])

    def play(self, game):
        self.set_running(True)
        self.job = {}
        threading.Thread(target=self.work, args=(game, self.job), daemon=True).start()
        self.poll(game)

    @staticmethod
    def work(game, job):
        # Runs off the UI thread, so it only fills in `job`; poll() updates the window.
        try:
            command = prepare(game, lambda text: job.update(status=text))
            job["status"] = f"Running {game.name}. Quit the game to play another."
            result = run(command, game.path)
            if result.returncode:
                job["error"] = result.stdout or f"Exit code {result.returncode}"
        except Exception as error:
            job["error"] = str(error)
        finally:
            job["done"] = True

    def poll(self, game):
        job = self.job
        if not job.get("done"):
            self.status.set(job.get("status", "Starting..."))
            self.after(150, self.poll, game)
            return
        self.set_running(False)
        self.status.set(READY if self.game else "")
        if "error" in job:
            messagebox.showerror(f"{game.name} stopped with an error", job["error"][-1500:])


if __name__ == "__main__":
    Launcher().mainloop()
