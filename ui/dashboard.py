"""Main window layout: header, camera card and tabbed side panel (Polish only)."""

import customtkinter as ctk

from core.i18n import t
from core.version import __version__
from ui.camera_preview import CameraPreview

CARD = "#171E2E"
FIELD = "#222B40"
FIELD_HOVER = "#2C3752"
ACCENT = "#4F7CFF"
ACCENT_HOVER = "#3D66E0"
DANGER = "#E5484D"
DANGER_HOVER = "#C93C41"
MUTED = "#93A0BC"
FONT = "Segoe UI"

GESTURES = (
    ("🧭", "Ruch kursora", "Poruszaj głową"),
    ("👈", "Lewy klik", "Krótko zamknij lewe oko"),
    ("✌", "Dwuklik", "Przytrzymaj zamknięte lewe oko"),
    ("👉", "Prawy klik", "Krótko zamknij prawe oko"),
    ("↕", "Przewijanie", "Prawe oko + głowa w górę lub w dół"),
    ("⏸", "Pauza", "4 wyraźne mrugnięcia obu oczami"),
    ("🎙", "Polecenie głosowe", "Zamknij oba oczy na 1,5 sekundy"),
    ("⎋", "Awaryjne zatrzymanie", "Ctrl + Shift + F9"),
)
VOICE = (
    ("„otwórz klawiaturę”", "klawiatura ekranowa"),
    ("„zmień okno”", "przełączenie okna"),
    ("„pulpit”", "pokazanie pulpitu"),
    ("„szukaj …”", "wyszukiwanie w Google"),
    ("„youtube”", "otwarcie YouTube"),
    ("„przeglądarka”", "przeglądarka internetowa"),
    ("„notatnik”, „kalkulator”", "uruchomienie programu"),
)

AUTHORS = ("Bohdan Karavaiev", "Kira Bevziuk")
# Ready-made components used by the project: name, what for, licence.
LIBRARIES = (
    ("MediaPipe FaceMesh (Google)", "wykrywanie punktów twarzy", "Apache 2.0"),
    ("Vosk i polski model mowy", "rozpoznawanie mowy offline", "Apache 2.0"),
    ("OpenCV", "obraz z kamery", "Apache 2.0"),
    ("NumPy", "obliczenia", "BSD"),
    ("CustomTkinter", "interfejs graficzny", "MIT"),
    ("Pillow", "obsługa obrazów", "MIT-CMU"),
    ("SpeechRecognition, PyAudio", "nagrywanie z mikrofonu", "BSD, MIT"),
    ("pyttsx3", "odpowiedzi głosowe", "MPL 2.0"),
    ("PyAutoGUI", "skróty klawiszowe", "BSD"),
    ("pystray", "ikona w zasobniku systemowym", "LGPL 3.0"),
    ("PyInstaller, Inno Setup", "plik .exe i instalator", "narzędzia budowania"),
)


def _label(master, text, size=14, bold=False, color=None, **kwargs):
    font = (FONT, size, "bold") if bold else (FONT, size)
    if color is not None:
        kwargs["text_color"] = color
    return ctk.CTkLabel(master, text=text, font=font, **kwargs)


def _card(master, title=None):
    card = ctk.CTkFrame(master, fg_color=CARD, corner_radius=16)
    card.pack(fill="x", pady=(0, 12), padx=2)
    if title:
        _label(card, title, 16, True, anchor="w").pack(fill="x", padx=16, pady=(14, 6))
    return card


def _secondary(master, text, command, **kwargs):
    return ctk.CTkButton(
        master,
        text=text,
        command=command,
        fg_color=FIELD,
        hover_color=FIELD_HOVER,
        font=(FONT, 14, "bold"),
        **kwargs,
    )


def _slider(card, title, low, high, value, command, fmt):
    row = ctk.CTkFrame(card, fg_color="transparent")
    row.pack(fill="x", padx=16, pady=(6, 0))
    _label(row, title, anchor="w").pack(side="left")
    shown = _label(row, fmt.format(value), 13, True, ACCENT)
    shown.pack(side="right")

    def changed(new):
        shown.configure(text=fmt.format(float(new)))
        command(new)

    slider = ctk.CTkSlider(card, from_=low, to=high, command=changed, height=18)
    slider.set(value)
    slider.pack(fill="x", padx=14, pady=(2, 10))
    return slider


def build_dashboard(app):
    root = ctk.CTkFrame(app, fg_color="transparent")
    root.pack(fill="both", expand=True, padx=18, pady=14)
    app._content = root

    header = ctk.CTkFrame(root, fg_color="transparent")
    header.pack(fill="x", pady=(0, 12))
    titles = ctk.CTkFrame(header, fg_color="transparent")
    titles.pack(side="left")
    app.label_title = _label(titles, "AeroAssist", 28, True, anchor="w")
    app.label_title.pack(anchor="w")
    _label(titles, "Sterowanie komputerem bez użycia rąk", 13, color=MUTED).pack(anchor="w")
    pill = ctk.CTkFrame(header, fg_color=CARD, corner_radius=20)
    pill.pack(side="right")
    app.label_status = _label(pill, t("status_stopped"), 14, True, "gray", wraplength=420)
    app.label_status.pack(padx=18, pady=8)

    body = ctk.CTkFrame(root, fg_color="transparent")
    body.pack(fill="both", expand=True)
    body.grid_columnconfigure(0, weight=3, uniform="body")
    body.grid_columnconfigure(1, weight=2, uniform="body")
    body.grid_rowconfigure(0, weight=1)

    left = ctk.CTkFrame(body, fg_color="transparent")
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
    # Packed first from the bottom so the buttons stay visible in a small window.
    actions = ctk.CTkFrame(left, fg_color="transparent")
    actions.pack(side="bottom", fill="x", pady=(10, 0))
    app.btn_toggle = ctk.CTkButton(
        actions,
        text=t("start_tracking"),
        command=app.toggle_system,
        height=58,
        corner_radius=14,
        font=(FONT, 19, "bold"),
    )
    app.btn_toggle.pack(fill="x")
    tiles = ctk.CTkFrame(actions, fg_color="transparent")
    tiles.pack(fill="x", pady=(10, 0))
    for column, (text, command) in enumerate(
        (
            ("⌨  Klawiatura", app.toggle_keyboard_ui),
            ("🎓  Samouczek", app.open_tutorial),
            ("⚙  Ustawienia", app.open_settings),
        )
    ):
        tiles.grid_columnconfigure(column, weight=1, uniform="tile")
        button = _secondary(tiles, text, command, height=52)
        button.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 8, 0))
        if column == 0:
            app.btn_keyboard = button
    app.preview = CameraPreview(left, width=640, height=360, fg_color=CARD, corner_radius=16)
    app.preview.pack(fill="both", expand=True)

    tabs = ctk.CTkFrame(body, fg_color="transparent")
    tabs.grid(row=0, column=1, sticky="nsew")
    pages = {}

    def show(name):
        for page in pages.values():
            page.pack_forget()
        pages[name].pack(fill="both", expand=True)

    names = ("Gesty", "Głos", "Kursor", "Kalibracja", "Autorzy")
    switch = ctk.CTkSegmentedButton(
        tabs, values=list(names), command=show, height=38, font=(FONT, 14, "bold")
    )
    switch.pack(fill="x", pady=(0, 10))
    for name in names:
        pages[name] = ctk.CTkScrollableFrame(tabs, fg_color="transparent")

    card = _card(pages["Gesty"], "Jak sterować")
    for icon, title, how in GESTURES:
        row = ctk.CTkFrame(card, fg_color=FIELD, corner_radius=10)
        row.pack(fill="x", padx=12, pady=3)
        _label(row, icon, 20, width=44).pack(side="left", padx=(6, 4), pady=6)
        texts = ctk.CTkFrame(row, fg_color="transparent")
        texts.pack(side="left", fill="x", expand=True, pady=4)
        _label(texts, title, 14, True, anchor="w", height=18).pack(fill="x")
        _label(texts, how, 12, color=MUTED, anchor="w", height=18).pack(fill="x")
    ctk.CTkFrame(card, fg_color="transparent", height=8).pack()

    card = _card(pages["Głos"], "Polecenia głosowe")
    _label(card, "Po sygnale powiedz po polsku:", 13, color=MUTED, anchor="w").pack(
        fill="x", padx=16
    )
    for phrase, effect in VOICE:
        row = ctk.CTkFrame(card, fg_color=FIELD, corner_radius=10)
        row.pack(fill="x", padx=12, pady=3)
        _label(row, phrase, 14, True, anchor="w", height=20).pack(fill="x", padx=12, pady=(6, 0))
        _label(row, effect, 12, color=MUTED, anchor="w", height=18).pack(
            fill="x", padx=12, pady=(0, 6)
        )
    ctk.CTkFrame(card, fg_color="transparent", height=8).pack()

    card = _card(pages["Kursor"], "Ruch kursora")
    settings = app.tracker.cursor_controller.settings
    app.label_sens = None
    app.slider_sens = _slider(
        card, t("sensitivity"), 1.0, 3.0, settings.sensitivity, app.change_sensitivity, "{:.1f}"
    )
    app.slider_smoothing = _slider(
        card, "Wygładzanie", 0.0, 0.95, settings.smoothing, app.change_smoothing, "{:.2f}"
    )
    app.slider_dead_zone = _slider(
        card, "Strefa martwa", 0.0, 10.0, settings.dead_zone, app.change_dead_zone, "{:.1f} px"
    )
    _secondary(card, t("reset_cursor"), app.reset_cursor_settings, height=38).pack(
        fill="x", padx=14, pady=(4, 14)
    )

    card = _card(pages["Kalibracja"], t("calib_title"))
    app.label_calibration = _label(card, t(app._calib_label_key), 13, color=MUTED, wraplength=330)
    app.label_calibration.pack(padx=16, pady=(0, 8))
    ctk.CTkButton(
        card,
        text=t("calib_start"),
        command=app.open_calibration,
        height=44,
        font=(FONT, 15, "bold"),
    ).pack(fill="x", padx=14, pady=4)
    for text, command in (
        (t("eye_calibration_button"), app.open_eye_calibration),
        (t("stability_button"), app.open_stability_test),
        (t("restore_default"), app.restore_default_calibration),
    ):
        _secondary(card, text, command, height=40).pack(fill="x", padx=14, pady=4)
    ctk.CTkFrame(card, fg_color="transparent", height=10).pack()

    card = _card(pages["Autorzy"], "O programie")
    _label(card, f"AeroAssist {__version__}", 13, color=MUTED, anchor="w").pack(fill="x", padx=16)
    _label(card, "Autorzy projektu:", 13, color=MUTED, anchor="w").pack(
        fill="x", padx=16, pady=(8, 0)
    )
    for author in AUTHORS:
        _label(card, author, 18, True, anchor="w").pack(fill="x", padx=16)
    _label(card, "Projekt informatyczny, sem. V", 13, color=MUTED, anchor="w").pack(
        fill="x", padx=16, pady=(4, 14)
    )

    card = _card(pages["Autorzy"], "Wykorzystane gotowe rozwiązania")
    for name, purpose, licence in LIBRARIES:
        row = ctk.CTkFrame(card, fg_color=FIELD, corner_radius=10)
        row.pack(fill="x", padx=12, pady=3)
        _label(row, name, 14, True, anchor="w", height=20).pack(fill="x", padx=12, pady=(6, 0))
        _label(row, f"{purpose} · {licence}", 12, color=MUTED, anchor="w", height=18).pack(
            fill="x", padx=12, pady=(0, 6)
        )
    _label(
        card,
        "Logika sterowania, gestów, kalibracji i interfejs to własny kod autorów.",
        12,
        color=MUTED,
        wraplength=340,
    ).pack(padx=16, pady=(6, 14))

    switch.set(names[0])
    show(names[0])
