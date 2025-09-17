# Python Executable Builder Toolkit 🛠

This toolkit lets you turn any Python script into a standalone Windows or macOS executable.

## Contents
| File | Purpose |
|------|---------|
| **compile_cli.py** | Command‑line interface that wraps PyInstaller. |
| **compile_gui.py** | Drag‑and‑drop GUI for non‑technical users. |
| Generated folders | `specs/`, `build/`, `dist_output/` created during builds. |

## Quick Start (CLI)

```bash
python compile_cli.py my_script.py --onefile --gui --icon=myicon.ico
```

## Quick Start (GUI)

```bash
python compile_gui.py
```

1. Select your `.py` file.
2. Choose options (one‑file, GUI, icon, etc.).
3. Click **Build**—watch the log window.

## Cross‑Compilation Notice
Build on the same OS/architecture you are targeting. For Windows → use Windows.

## Data Files
Use the **extra data** field or `--add-data`:

```
assets\images:assets/images
settings.json:.
```

## License
MIT
