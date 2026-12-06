# PyInstaller spec: one-folder build (mediapipe is too heavy for a one-file exe).
# Build with:  venv\Scripts\python.exe -m PyInstaller installer\AeroAssist.spec --noconfirm
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

root = Path(SPECPATH).parent

datas = [(str(root / "assets"), "assets")]
datas += collect_data_files("customtkinter")
datas += collect_data_files("mediapipe", includes=["modules/**/*.tflite", "modules/**/*.binarypb",
                                                   "modules/**/*.txt", "python/**/*.binarypb"])
binaries = collect_dynamic_libs("mediapipe")

a = Analysis(
    [str(root / "main.py")],
    pathex=[str(root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=["pystray._win32", "PIL._tkinter_finder", "pyttsx3.drivers.sapi5", "win32com"],
    excludes=["pytest", "ruff", "scipy", "pandas", "tensorflow", "jax", "torch"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="AeroAssist",
    console=False,
    icon=str(root / "assets" / "app_icon.ico"),
    version=str(root / "installer" / "version_info.txt"),
)
coll = COLLECT(exe, a.binaries, a.datas, name="AeroAssist")
