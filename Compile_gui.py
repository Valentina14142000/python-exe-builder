#!/usr/bin/env pythonw
"""Drag‑and‑drop GUI for compile_cli.py – now accepts any common image format for icons (.ico, .png, .jpg, .bmp, .icns).""" 
import sys, subprocess, threading
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk, messagebox

SCRIPT_DIR = Path(__file__).resolve().parent

# ───────────────────────────── helper callbacks ──────────────────────────────

def run_builder(cmd: list[str]):
    """Launch compile_cli.py and stream its output into a live log window."""
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, cwd=SCRIPT_DIR)

    log_win = tk.Toplevel(root)
    log_win.title("Build log")
    txt = tk.Text(log_win, wrap="word")
    txt.pack(fill="both", expand=True)

    for line in proc.stdout:
        txt.insert("end", line)
        txt.see("end")
        root.update_idletasks()

    proc.wait()
    if proc.returncode == 0:
        messagebox.showinfo("Success", "Build finished successfully!")
    else:
        messagebox.showerror("Error", f"Build failed (exit code {proc.returncode})")


def browse_script():
    f = filedialog.askopenfilename(filetypes=[("Python files", "*.py")])
    if f:
        script_var.set(f)
        name_var.set(Path(f).stem)


def browse_out():
    folder = filedialog.askdirectory()
    if folder:
        out_var.set(folder)


def browse_icon():
    """Pick any image; CLI will convert if needed."""
    ft = [
        ("Image files", "*.ico *.png *.jpg *.jpeg *.bmp *.icns"),
        ("All files", "*.*"),
    ]
    f = filedialog.askopenfilename(filetypes=ft)
    if f:
        icon_var.set(f)

# ─────────────────────────── dynamic add‑data rows ───────────────────────────

data_vars: list[tk.StringVar] = []

def add_data_row():
    row = ttk.Frame(data_frame)
    row.pack(fill="x", pady=2)

    var = tk.StringVar()
    data_vars.append(var)

    entry = ttk.Entry(row, textvariable=var, width=45)
    entry.pack(side="left", fill="x", expand=True)

    def browse_file():
        src = filedialog.askopenfilename()
        if src:
            sep = ";" if sys.platform.startswith("win") else ":"
            entry.delete(0, tk.END)
            entry.insert(0, f"{src}{sep}.")

    ttk.Button(row, text="Browse", command=browse_file).pack(side="left", padx=2)
    ttk.Button(row, text="Remove", command=lambda: _remove_row(row, var)).pack(side="left", padx=2)

def _remove_row(row, var):
    data_vars.remove(var)
    row.destroy()

# ─────────────────────────────── build action ────────────────────────────────

def build():
    script = script_var.get().strip()
    if not script or not Path(script).is_file():
        messagebox.showerror("Missing", "Please select a valid Python script.")
        return

    cmd = [sys.executable, str(SCRIPT_DIR / "compile_cli.py"), script]

    if name_var.get().strip():
        cmd += ["--name", name_var.get().strip()]
    if out_var.get().strip():
        cmd += ["--out", out_var.get().strip()]
    if onefile_var.get():
        cmd.append("--onefile")
    if gui_var.get():
        cmd.append("--gui")
    if icon_var.get().strip():
        cmd += ["--icon", icon_var.get().strip()]

    for var in data_vars:
        v = var.get().strip()
        if v:
            cmd += ["--add-data", v]

    threading.Thread(target=run_builder, args=(cmd,), daemon=True).start()

# ────────────────────────────────── UI setup ─────────────────────────────────
root = tk.Tk()
root.title("Python ➜ EXE Builder")

frm = ttk.Frame(root, padding=12)
frm.pack(fill="both", expand=True)

script_var = tk.StringVar()
name_var   = tk.StringVar()
out_var    = tk.StringVar(value="dist_output")
icon_var   = tk.StringVar()
onefile_var= tk.BooleanVar(value=True)
gui_var    = tk.BooleanVar(value=False)


def add_row(label: str, var: tk.StringVar, browse_cb=None):
    row = ttk.Frame(frm)
    row.pack(fill="x", pady=4)
    ttk.Label(row, text=label, width=22).pack(side="left")
    ttk.Entry(row, textvariable=var, width=48).pack(side="left", fill="x", expand=True)
    if browse_cb:
        ttk.Button(row, text="Browse", command=browse_cb).pack(side="left", padx=4)

add_row("Python script:", script_var, browse_script)
add_row("Executable name:", name_var)
add_row("Output folder:", out_var, browse_out)
add_row("App icon (image):", icon_var, browse_icon)

# Data‑files section
label = ttk.Label(frm, text="Add Data Files (src;dest on Windows, src:dest on macOS/Linux):")
label.pack(anchor="w", pady=(10, 2))

data_frame = ttk.Frame(frm)
data_frame.pack(fill="x")

ttk.Button(frm, text="+ Add File", command=add_data_row).pack(anchor="w", pady=4)

# Options
opts = ttk.Frame(frm)
opts.pack(fill="x", pady=4)

ttk.Checkbutton(opts, text="One‑file bundle", variable=onefile_var).pack(side="left")

ttk.Checkbutton(opts, text="GUI (hide console)", variable=gui_var).pack(side="left", padx=8)

# Build button

ttk.Button(frm, text="Build", command=build).pack(pady=8)

root.mainloop()
