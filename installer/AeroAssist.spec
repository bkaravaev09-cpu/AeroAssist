# PyInstaller spec: one-folder build (mediapipe is too heavy for a one-file exe).
# Build with:  venv\Scripts\python.exe -m PyInstaller installer\AeroAssist.spec --noconfirm
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

root = Path(SPECPATH).parent

model = root / "models" / "vosk-pl"
if not model.is_dir():
    raise SystemExit("Speech model missing: run  python scripts/get_speech_model.py")

datas = [(str(root / "assets"), "assets"), (str(model), "models/vosk-pl")]
datas += collect_data_files("vosk")
datas += collect_data_files("customtkinter")
datas += collect_data_files("mediapipe", includes=["modules/**/*.tflite", "modules/**/*.binarypb",
                                                   "modules/**/*.txt", "python/**/*.binarypb"])
binaries = collect_dynamic_libs("mediapipe") + collect_dynamic_libs("vosk")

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
