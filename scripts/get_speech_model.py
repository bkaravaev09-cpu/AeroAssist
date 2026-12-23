"""Download the Polish Vosk model into models/vosk-pl (needed once, before building)."""

import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

NAME = "vosk-model-small-pl-0.22"
URL = f"https://alphacephei.com/vosk/models/{NAME}.zip"
TARGET = Path(__file__).resolve().parent.parent / "models" / "vosk-pl"


def main():
    if TARGET.is_dir():
        print(f"Speech model already present: {TARGET}")
        return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    # Temporary files stay next to the project, not on the system drive.
    with tempfile.TemporaryDirectory(dir=TARGET.parent) as folder:
        archive = Path(folder) / f"{NAME}.zip"
        print(f"Downloading {URL}")
        urllib.request.urlretrieve(URL, archive)
        with zipfile.ZipFile(archive) as bundle:
            bundle.extractall(folder)
        shutil.move(str(Path(folder) / NAME), TARGET)
    print(f"Speech model ready: {TARGET}")


if __name__ == "__main__":
    main()
