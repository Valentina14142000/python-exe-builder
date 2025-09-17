import argparse, subprocess, sys, shutil, tempfile 
from pathlib import Path
from PIL import Image

def copy_data_files(add_data, dist_dir):
    sep = ";" if sys.platform.startswith("win") else ":"
    for item in add_data or []:
        src, dest = item.split(";" if ";" in item else ":", 1)
        src_path = Path(src).resolve()
        dest_path = Path(dist_dir) / dest
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        if src_path.is_file():
            shutil.copy2(src_path, dest_path)
        elif src_path.is_dir():
            shutil.copytree(src_path, dest_path, dirs_exist_ok=True)

def build_command(args):
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable, "-m", "PyInstaller",
        args.script,
        "--name", args.name or Path(args.script).stem,
        "--distpath", str(out),
        "--specpath", str(out / "specs"),
        "--workpath", str(out / "build"),
        "--clean",
    ]

    if args.onefile:
        cmd.append("--onefile")
    if args.gui:
        cmd.append("--noconsole")

    # icon with auto-conversion
    if args.icon:
        icon = Path(args.icon).resolve()
        if not icon.exists():
            raise FileNotFoundError(f"Icon not found: {icon}")

        if sys.platform.startswith("win") and icon.suffix.lower() != ".ico":
            temp_icon = Path(tempfile.gettempdir()) / f"{icon.stem}.ico"
            img = Image.open(icon).convert("RGBA")
            img.save(temp_icon, format="ICO", sizes=[(256, 256)])
            icon = temp_icon

        cmd += ["--icon", str(icon)]

    # add-data (passed for bundling but also copied afterward)
    sep = ";" if sys.platform.startswith("win") else ":"
    for item in args.add_data or []:
        try:
            src, dest = item.split(";" if ";" in item else ":", 1)
        except ValueError:
            raise ValueError(f"Invalid --add-data format: {item}")
        src_path = Path(src).resolve()
        if not src_path.exists():
            raise FileNotFoundError(f"Data file/folder not found: {src_path}")
        cmd += ["--add-data", f"{src_path}{sep}{dest}"]

    return cmd

def main():
    ap = argparse.ArgumentParser(description="Python Build Toolkit CLI")
    ap.add_argument("script", help="Python script to compile")
    ap.add_argument("--name", help="Output executable name")
    ap.add_argument("--out", default="dist", help="Output directory")
    ap.add_argument("--onefile", action="store_true", help="Single-file bundle")
    ap.add_argument("--gui", action="store_true", help="Hide console window")
    ap.add_argument("--icon", help="Icon file (.ico, .png, .jpg, etc.)")
    ap.add_argument("--add-data", action="append",
                    help="Extra file/folder to copy and optionally bundle (format: src;dest)")

    args = ap.parse_args()

    cmd = build_command(args)
    print("Running:\n ", " \\\n  ".join(cmd))
    subprocess.check_call(cmd)

    # Copy extra files next to the .exe
    exe_output = Path(args.out)
    copy_data_files(args.add_data, exe_output)

if __name__ == "__main__":
    main()
