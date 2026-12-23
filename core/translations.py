"""UI strings in Polish (reference), Russian, Ukrainian and English.

Every language must define exactly the same keys with the same ``{placeholders}``;
``tests/test_i18n.py`` enforces it. Polish is the reference and the default.
"""

PL = {
    # --- main window ---
    "app_title": "AeroAssist - Sterowanie komputerem",
    "language_label": "Język interfejsu",
    "start_tracking": "Uruchom sterowanie",
    "stop_tracking": "Zatrzymaj sterowanie",
    "stopping_button": "Zatrzymywanie…",
    "keyboard_button": "Klawiatura ekranowa",
    "status_stopped": "Status: Zatrzymany",
    "status_paused": "Status: Zatrzymany (Pauza)",
    "status_starting": "Status: Uruchamianie kamery…",
    "status_stopping": "Status: Zatrzymywanie kamery…",
    "status_active": "Status: Aktywny (Śledzenie twarzy)",
    "sensitivity": "Czułość kursora",
    "smoothing": "Wygładzanie ruchu (więcej = płynniej)",
    "dead_zone": "Strefa martwa (0–10 pikseli)",
    "reset_cursor": "Przywróć ustawienia domyślne",
    "calib_title": "Kalibracja kursora",
    "calib_active": "Kalibracja aktywna",
    "calib_none": "Nie skalibrowano",
    "calib_preview": "Kalibracja aktywna — podgląd",
    "calib_saved": "Kalibracja zakończona — aktywna",
    "calib_restore_failed": "Nie można przywrócić domyślnej kalibracji.",
    "calib_start": "Rozpocznij kalibrację",
    "calib_repeat": "Powtórz kalibrację",
    "stability_button": "Test stabilności (wygładzanie)",
    "restore_default": "Przywróć domyślne",
    "stability_done": (
        "Test zakończony{saved}. Czułość: {sensitivity:.2f}, "
        "wygładzanie: {smoothing:.2f}, strefa martwa: {dead_zone:.1f}px"
    ),
    "not_saved": " (nie zapisano na dysku)",
    "voice_start_failed": "Nie można uruchomić asystenta głosowego.",
    "voice_error": "Błąd asystenta głosowego.",
    "camera_inactive": "Kamera nieaktywna",
    "camera_starting": "Uruchamianie kamery…",
    "thread_failed": "Nie można uruchomić wątku kamery. Spróbuj ponownie.",
    "camera_open_failed": "Nie można otworzyć kamery. Sprawdź połączenie i uprawnienia.",
    "camera_lost": "Utracono połączenie z kamerą. Sprawdź kamerę i uruchom ponownie.",
    "processing_error": "Błąd przetwarzania obrazu. Uruchom sterowanie ponownie.",
    "tracking_paused": "Śledzenie wstrzymane. Powtórz punkt, aby wznowić.",
    "preview_failed": "Nie można wyświetlić podglądu kamery",
    "help_text": (
        "Instrukcja obsługi:\n"
        "• Ruch głowy — płynne przesuwanie kursora\n"
        "• Mocne pochylenie głowy — autoprzesuwanie do krawędzi (bez kalibracji)\n"
        "• Mrugnięcie lewym okiem — lewy klik\n"
        "• Przytrzymanie lewego oka (≥ 0,8 s) — podwójny klik\n"
        "• Krótkie mrugnięcie prawym okiem — prawy klik\n"
        "• Prawe oko zamknięte + lekkie uniesienie/opuszczenie głowy — przewijanie "
        "w górę/dół, dopóki oko jest zamknięte (kursor stoi w miejscu)\n"
        "• Zamknięcie obu oczu (> 1,5 s) — asystent głosowy\n"
        "• 4 szybkie mrugnięcia — zatrzymanie / pauza śledzenia\n"
        "\n"
        "Polecenia głosowe (po sygnale „Słucham polecenia”, ok. 5 s na wypowiedź):\n"
        "• „Szukaj …” / „Znajdź …” / „Szukaj w Google …” — wyszukiwanie w Google\n"
        "• „YouTube” — otwiera YouTube\n"
        "• „Przeglądarka” / „Internet” — otwiera Google w przeglądarce\n"
        "• „Zamknij / Schowaj / Wyłącz klawiaturę” — zamyka klawiaturę ekranową\n"
        "• „Otwórz / Uruchom klawiaturę”, „Klawiatura” — otwiera klawiaturę ekranową\n"
        "• „Zmień język” — przełącza układ klawiatury\n"
        "• „Przełącz”, „Zmień okno”, „Następne” — przełącza okno (Alt+Tab)\n"
        "• „Pulpit” / „Zminimalizuj” — pokazuje pulpit (Win+D)\n"
        "• „Notatnik” — otwiera Notatnik\n"
        "• „Kalkulator” — otwiera Kalkulator\n"
        "Inne polecenie: asystent powtórzy, co rozpoznał.\n"
        "Klawiaturę ekranową można przesunąć: przeciągnij pasek u góry myszą albo kliknij "
        "pasek, przesuń kursor w nowe miejsce i kliknij ponownie."
    ),
    # --- camera preview ---
    "no_valid_image": "Brak poprawnego obrazu z kamery",
    "no_new_frames": "Brak nowych klatek z kamery",
    "preview_indicators": "Kamera: {camera}  ·  {face}\nŚledzenie: {tracking}  ·  FPS: {fps:.1f}",
    "camera_on": "Aktywna",
    "camera_off": "Nieaktywna",
    "face_found": "Wykryto twarz",
    "face_missing": "Nie wykryto twarzy",
    "tracking_on": "Aktywne",
    "tracking_off": "Wstrzymane",
    "show_landmarks": "Pokaż punkty twarzy",
    # --- five-point calibration window ---
    "calib_window_title": "Kalibracja kursora — ruchy głowy",
    "calib_intro": "Kalibracja pomoże dopasować ruch kursora do Twoich ruchów głowy.",
    "calib_intro_status": (
        "Po rozpoczęciu kursor zatrzyma się, a 5 punktów przejdzie automatycznie — "
        "niczego nie trzeba klikać. Patrz na żółty punkt i kieruj tam głowę."
    ),
    "instr_0": "Ustaw głowę w wygodnej, neutralnej pozycji.",
    "instr_1": "Obróć lub pochyl głowę wygodnie w lewo.",
    "instr_2": "Obróć lub pochyl głowę wygodnie w prawo.",
    "instr_3": "Skieruj głowę wygodnie w górę.",
    "instr_4": "Skieruj głowę wygodnie w dół.",
    "name_0": "Środek",
    "name_1": "Lewo",
    "name_2": "Prawo",
    "name_3": "Góra",
    "name_4": "Dół",
    "hint_1": "Obróć głowę bardziej w lewo.",
    "hint_2": "Obróć głowę bardziej w prawo.",
    "hint_3": "Unieś głowę bardziej w górę.",
    "hint_4": "Opuść głowę bardziej w dół.",
    "btn_next": "Dalej",
    "btn_previous": "Poprzedni punkt",
    "btn_repeat_point": "Powtórz punkt",
    "btn_save_calibration": "Zapisz kalibrację",
    "btn_cancel": "Anuluj",
    "btn_collect": "Zbierz próbki",
    "btn_finish": "Zakończ",
    "wait_for_camera_stop": "Poczekaj na zatrzymanie kamery i spróbuj ponownie.",
    "point_heading": "Punkt {number}/5 — {name}",
    "auto_collect_hint": " Zbieranie rozpocznie się samo.",
    "head_not_eyes": "Ruszaj głową, nie tylko oczami. Kursor jest zatrzymany na czas pomiaru.",
    "camera_not_ready": "Kamera nie jest jeszcze gotowa. Spróbuj ponownie.",
    "take_pose": "Przyjmij pozycję. Zbieranie rozpocznie się za chwilę…",
    "collect_countdown": "{instruction} Zbieranie za {seconds:.1f} s…",
    "no_face_head": "Nie wykryto twarzy. Ustaw głowę w polu kamery.",
    "then_hold": " Potem utrzymaj pozycję.",
    "point_saved": "Punkt zapisany. ",
    "computing": "Obliczam kalibrację…",
    "next_soon": "Za chwilę następny punkt.",
    "samples_progress": "Próbki: {count}/{total}. Czekam na stabilną pozycję.",
    "calib_done_heading": "Kalibracja zakończona — sprawdź ruch kursora",
    "calib_done_text": (
        "Poruszaj głową i sprawdź zasięg kursora. Zapisz wynik albo powtórz kalibrację."
    ),
    "calib_done_status": (
        "Podgląd nie zmienia zapisanego pliku. Anulowanie przywróci poprzednie ustawienia."
    ),
    "cursor_released": " Kursor odblokowany — wybierz „Powtórz punkt”.",
    "no_stable": "Brak stabilnych pomiarów. Sprawdź kamerę i powtórz punkt.",
    "no_frames": "Brak nowych klatek. Sprawdź kamerę lub powtórz punkt.",
    "save_failed": (
        "Nie można zapisać kalibracji. Przywrócono poprzednie ustawienia. "
        "Spróbuj ponownie lub anuluj."
    ),
    "restore_failed": "Nie można usunąć zapisanej kalibracji. Sprawdź uprawnienia.",
    # --- calibration errors ---
    "err_invalid_values": "Nieprawidłowe wartości kalibracji. Powtórz pomiary.",
    "err_range": "Zakres ruchu jest zbyt mały lub kierunki są odwrócone. Powtórz odpowiedni punkt.",
    "err_no_position": "Brak poprawnej pozycji głowy lub wymiarów ekranu.",
    "err_unknown_point": "Nieznany punkt kalibracji.",
    "err_missing_points": "Brakuje stabilnych pomiarów. Uzupełnij wszystkie pięć punktów.",
    "err_nothing_to_save": "Brak poprawnej kalibracji do zapisania.",
    # --- stability test ---
    "stab_title": "Test stabilności kursora",
    "stab_stage": "Etap {number}/{total}: {title}",
    "stab_position_title": "Ustaw głowę przed kamerą",
    "stab_position_text": (
        "Ustaw głowę tak, aby punkt był w zielonej ramce, i przytrzymaj 1 sekundę. "
        "Kursor jest zatrzymany, a kolejne etapy włączą się same."
    ),
    "stab_amplitude_title": "Maksymalna amplituda ruchu",
    "stab_amplitude_text": (
        "Poruszaj głową do skrajnych pozycji: lewo, prawo, góra, dół. "
        "Pomiar potrwa {seconds:.0f} sekund."
    ),
    "stab_stability_title": "Test stabilności",
    "stab_stability_text": "Trzymaj głowę nieruchomo przez {seconds:.0f} sekund. Mierzę drgania.",
    "stab_no_face": "Nie wykryto twarzy. Ustaw się przed kamerą.",
    "stab_amplitude_progress": "Amplituda: {peak:.3f} | Pozostało: {remaining:.1f}s",
    "stab_samples_progress": "Próbki: {count} | Pozostało: {remaining:.1f}s",
    "stab_center_hint": "Ustaw głowę centralnie (punkt w zielonej ramce).",
    "stab_too_few": "Za mało próbek. Powtórz test stabilności.",
    "stab_start_failed": "Nie można uruchomić śledzenia. Spróbuj ponownie.",
    "stab_fine_mode": "Tryb precyzyjny (dla małych przycisków)",
    # --- on-screen keyboard ---
    "osk_handle": "≡  Przeciągnij lub kliknij, aby przesunąć",
    "osk_handle_following": "≡  Przesuń kursor w nowe miejsce i kliknij, aby upuścić",
    "osk_to_top": "Na górę ekranu",
    "osk_to_bottom": "Na dół ekranu",
    "key_space": "Spacja",
    "key_enter": "Enter",
    "key_close": "Zamknij",
    "key_shift": "Aa",
    # --- voice assistant ---
    "v_listening": "Słucham polecenia",
    "v_timeout": "Koniec czasu oczekiwania",
    "v_not_understood": "Nie zrozumiałam polecenia",
    "v_mic_problem": "Problem z mikrofonem",
    "v_search": "Szukam w Google: {query}",
    "v_youtube": "Otwieram YouTube",
    "v_browser": "Uruchamiam przeglądarkę",
    "v_kb_close": "Zamykam klawiaturę",
    "v_kb_open": "Uruchamiam klawiaturę ekranową",
    "v_kb_language": "Zmieniam układ klawiatury",
    "v_window": "Przełączam okno",
    "v_desktop": "Pokazuję pulpit",
    "v_notepad": "Otwieram notatnik",
    "v_calculator": "Włączam kalkulator",
    "v_recognized": "Rozpoznano: {command}",
}

RU = {
    "app_title": "AeroAssist — управление компьютером",
    "language_label": "Язык интерфейса",
    "start_tracking": "Запустить управление",
    "stop_tracking": "Остановить управление",
    "stopping_button": "Остановка…",
    "keyboard_button": "Экранная клавиатура",
    "status_stopped": "Статус: остановлено",
    "status_paused": "Статус: остановлено (пауза)",
    "status_starting": "Статус: запуск камеры…",
    "status_stopping": "Статус: остановка камеры…",
    "status_active": "Статус: активно (отслеживание лица)",
    "sensitivity": "Чувствительность курсора",
    "smoothing": "Сглаживание движения (больше = плавнее)",
    "dead_zone": "Мёртвая зона (0–10 пикселей)",
    "reset_cursor": "Восстановить настройки по умолчанию",
    "calib_title": "Калибровка курсора",
    "calib_active": "Калибровка активна",
    "calib_none": "Не откалибровано",
    "calib_preview": "Калибровка активна — предпросмотр",
    "calib_saved": "Калибровка завершена — активна",
    "calib_restore_failed": "Не удалось восстановить калибровку по умолчанию.",
    "calib_start": "Начать калибровку",
    "calib_repeat": "Повторить калибровку",
    "stability_button": "Тест стабильности (сглаживание)",
    "restore_default": "Восстановить по умолчанию",
    "stability_done": (
        "Тест завершён{saved}. Чувствительность: {sensitivity:.2f}, "
        "сглаживание: {smoothing:.2f}, мёртвая зона: {dead_zone:.1f}px"
    ),
    "not_saved": " (не сохранено на диск)",
    "voice_start_failed": "Не удалось запустить голосовой ассистент.",
    "voice_error": "Ошибка голосового ассистента.",
    "camera_inactive": "Камера неактивна",
    "camera_starting": "Запуск камеры…",
    "thread_failed": "Не удалось запустить поток камеры. Попробуйте ещё раз.",
    "camera_open_failed": "Не удалось открыть камеру. Проверьте подключение и разрешения.",
    "camera_lost": "Потеряно соединение с камерой. Проверьте камеру и запустите снова.",
    "processing_error": "Ошибка обработки изображения. Запустите управление снова.",
    "tracking_paused": "Отслеживание приостановлено. Повторите точку, чтобы продолжить.",
    "preview_failed": "Не удалось показать изображение камеры",
    "help_text": (
        "Инструкция:\n"
        "• Движение головы — плавное перемещение курсора\n"
        "• Сильный наклон головы — автоперемещение к краю экрана (без калибровки)\n"
        "• Моргание левым глазом — левый клик\n"
        "• Удержание левого глаза (≥ 0,8 с) — двойной клик\n"
        "• Короткое моргание правым глазом — правый клик\n"
        "• Правый глаз закрыт + лёгкий подъём/опускание головы — прокрутка вверх/вниз, "
        "пока глаз закрыт (курсор стоит на месте)\n"
        "• Закрытие обоих глаз (> 1,5 с) — голосовой ассистент\n"
        "• 4 быстрых моргания — остановка / пауза отслеживания\n"
        "\n"
        "Голосовые команды (после сигнала «Слушаю команду», около 5 с на фразу):\n"
        "• «Ищи …» / «Найди …» — поиск в Google\n"
        "• «Ютуб» — открывает YouTube\n"
        "• «Браузер» / «Интернет» — открывает Google в браузере\n"
        "• «Закрой / Скрой / Выключи клавиатуру» — закрывает экранную клавиатуру\n"
        "• «Открой / Включи клавиатуру», «Клавиатура» — открывает экранную клавиатуру\n"
        "• «Смени язык» — переключает раскладку клавиатуры\n"
        "• «Переключи», «Смени окно», «Следующее окно» — переключает окно (Alt+Tab)\n"
        "• «Рабочий стол» / «Сверни» — показывает рабочий стол (Win+D)\n"
        "• «Блокнот» — открывает Блокнот\n"
        "• «Калькулятор» — открывает Калькулятор\n"
        "Другая команда: ассистент повторит, что распознал.\n"
        "Экранную клавиатуру можно переместить: перетащите верхнюю полосу мышью или "
        "кликните по полосе, переместите курсор на новое место и кликните ещё раз."
    ),
    "no_valid_image": "Нет корректного изображения с камеры",
    "no_new_frames": "Нет новых кадров с камеры",
    "preview_indicators": "Камера: {camera}  ·  {face}\nОтслеживание: {tracking}  ·  FPS: {fps:.1f}",
    "camera_on": "Активна",
    "camera_off": "Неактивна",
    "face_found": "Лицо обнаружено",
    "face_missing": "Лицо не обнаружено",
    "tracking_on": "Активно",
    "tracking_off": "Приостановлено",
    "show_landmarks": "Показывать точки лица",
    "calib_window_title": "Калибровка курсора — движения головы",
    "calib_intro": "Калибровка подстроит движение курсора под ваши движения головы.",
    "calib_intro_status": (
        "После начала курсор остановится, а 5 точек пройдут автоматически — "
        "ничего нажимать не нужно. Смотрите на жёлтую точку и направляйте голову туда."
    ),
    "instr_0": "Поместите голову в удобное нейтральное положение.",
    "instr_1": "Удобно поверните или наклоните голову влево.",
    "instr_2": "Удобно поверните или наклоните голову вправо.",
    "instr_3": "Удобно направьте голову вверх.",
    "instr_4": "Удобно направьте голову вниз.",
    "name_0": "Центр",
    "name_1": "Влево",
    "name_2": "Вправо",
    "name_3": "Вверх",
    "name_4": "Вниз",
    "hint_1": "Поверните голову ещё больше влево.",
    "hint_2": "Поверните голову ещё больше вправо.",
    "hint_3": "Поднимите голову ещё выше.",
    "hint_4": "Опустите голову ещё ниже.",
    "btn_next": "Далее",
    "btn_previous": "Предыдущая точка",
    "btn_repeat_point": "Повторить точку",
    "btn_save_calibration": "Сохранить калибровку",
    "btn_cancel": "Отмена",
    "btn_collect": "Собрать данные",
    "btn_finish": "Завершить",
    "wait_for_camera_stop": "Дождитесь остановки камеры и попробуйте ещё раз.",
    "point_heading": "Точка {number}/5 — {name}",
    "auto_collect_hint": " Сбор начнётся автоматически.",
    "head_not_eyes": "Двигайте головой, а не только глазами. Курсор остановлен на время измерения.",
    "camera_not_ready": "Камера ещё не готова. Попробуйте ещё раз.",
    "take_pose": "Примите положение. Сбор начнётся через мгновение…",
    "collect_countdown": "{instruction} Сбор через {seconds:.1f} с…",
    "no_face_head": "Лицо не обнаружено. Поместите голову в поле зрения камеры.",
    "then_hold": " Затем удерживайте положение.",
    "point_saved": "Точка сохранена. ",
    "computing": "Вычисляю калибровку…",
    "next_soon": "Сейчас начнётся следующая точка.",
    "samples_progress": "Выборки: {count}/{total}. Ожидаю стабильное положение.",
    "calib_done_heading": "Калибровка завершена — проверьте движение курсора",
    "calib_done_text": (
        "Двигайте головой и проверьте охват курсора. Сохраните результат или повторите калибровку."
    ),
    "calib_done_status": (
        "Предпросмотр не меняет сохранённый файл. Отмена вернёт прежние настройки."
    ),
    "cursor_released": " Курсор разблокирован — выберите «Повторить точку».",
    "no_stable": "Нет стабильных измерений. Проверьте камеру и повторите точку.",
    "no_frames": "Нет новых кадров. Проверьте камеру или повторите точку.",
    "save_failed": (
        "Не удалось сохранить калибровку. Возвращены прежние настройки. "
        "Попробуйте ещё раз или отмените."
    ),
    "restore_failed": "Не удалось удалить сохранённую калибровку. Проверьте права доступа.",
    "err_invalid_values": "Недопустимые значения калибровки. Повторите измерения.",
    "err_range": "Диапазон движения слишком мал или направления перепутаны. Повторите нужную точку.",
    "err_no_position": "Нет корректного положения головы или размеров экрана.",
    "err_unknown_point": "Неизвестная точка калибровки.",
    "err_missing_points": "Не хватает стабильных измерений. Пройдите все пять точек.",
    "err_nothing_to_save": "Нет корректной калибровки для сохранения.",
    "stab_title": "Тест стабильности курсора",
    "stab_stage": "Этап {number}/{total}: {title}",
    "stab_position_title": "Поместите голову перед камерой",
    "stab_position_text": (
        "Поместите голову так, чтобы точка была в зелёной рамке, и удерживайте 1 секунду. "
        "Курсор остановлен, следующие этапы включатся сами."
    ),
    "stab_amplitude_title": "Максимальная амплитуда движения",
    "stab_amplitude_text": (
        "Двигайте головой в крайние положения: влево, вправо, вверх, вниз. "
        "Измерение займёт {seconds:.0f} секунд."
    ),
    "stab_stability_title": "Тест стабильности",
    "stab_stability_text": "Держите голову неподвижно {seconds:.0f} секунд. Измеряю дрожание.",
    "stab_no_face": "Лицо не обнаружено. Сядьте перед камерой.",
    "stab_amplitude_progress": "Амплитуда: {peak:.3f} | Осталось: {remaining:.1f} с",
    "stab_samples_progress": "Выборки: {count} | Осталось: {remaining:.1f} с",
    "stab_center_hint": "Поместите голову по центру (точка в зелёной рамке).",
    "stab_too_few": "Слишком мало данных. Повторите тест стабильности.",
    "stab_start_failed": "Не удалось запустить отслеживание. Попробуйте ещё раз.",
    "stab_fine_mode": "Точный режим (для маленьких кнопок)",
    "osk_handle": "≡  Перетащите или кликните, чтобы переместить",
    "osk_handle_following": "≡  Переместите курсор на новое место и кликните, чтобы отпустить",
    "osk_to_top": "Наверх экрана",
    "osk_to_bottom": "Вниз экрана",
    "key_space": "Пробел",
    "key_enter": "Enter",
    "key_close": "Закрыть",
    "key_shift": "Aa",
    "v_listening": "Слушаю команду",
    "v_timeout": "Время ожидания истекло",
    "v_not_understood": "Не поняла команду",
    "v_mic_problem": "Проблема с микрофоном",
    "v_search": "Ищу в Google: {query}",
    "v_youtube": "Открываю YouTube",
    "v_browser": "Запускаю браузер",
    "v_kb_close": "Закрываю клавиатуру",
    "v_kb_open": "Открываю экранную клавиатуру",
    "v_kb_language": "Меняю раскладку клавиатуры",
    "v_window": "Переключаю окно",
    "v_desktop": "Показываю рабочий стол",
    "v_notepad": "Открываю блокнот",
    "v_calculator": "Запускаю калькулятор",
    "v_recognized": "Распознано: {command}",
}

UK = {
    "app_title": "AeroAssist — керування комп’ютером",
    "language_label": "Мова інтерфейсу",
    "start_tracking": "Запустити керування",
    "stop_tracking": "Зупинити керування",
    "stopping_button": "Зупинка…",
    "keyboard_button": "Екранна клавіатура",
    "status_stopped": "Статус: зупинено",
    "status_paused": "Статус: зупинено (пауза)",
    "status_starting": "Статус: запуск камери…",
    "status_stopping": "Статус: зупинка камери…",
    "status_active": "Статус: активно (відстеження обличчя)",
    "sensitivity": "Чутливість курсора",
    "smoothing": "Згладжування руху (більше = плавніше)",
    "dead_zone": "Мертва зона (0–10 пікселів)",
    "reset_cursor": "Відновити типові налаштування",
    "calib_title": "Калібрування курсора",
    "calib_active": "Калібрування активне",
    "calib_none": "Не відкалібровано",
    "calib_preview": "Калібрування активне — попередній перегляд",
    "calib_saved": "Калібрування завершено — активне",
    "calib_restore_failed": "Не вдалося відновити типове калібрування.",
    "calib_start": "Почати калібрування",
    "calib_repeat": "Повторити калібрування",
    "stability_button": "Тест стабільності (згладжування)",
    "restore_default": "Відновити типові",
    "stability_done": (
        "Тест завершено{saved}. Чутливість: {sensitivity:.2f}, "
        "згладжування: {smoothing:.2f}, мертва зона: {dead_zone:.1f}px"
    ),
    "not_saved": " (не збережено на диск)",
    "voice_start_failed": "Не вдалося запустити голосовий асистент.",
    "voice_error": "Помилка голосового асистента.",
    "camera_inactive": "Камера неактивна",
    "camera_starting": "Запуск камери…",
    "thread_failed": "Не вдалося запустити потік камери. Спробуйте ще раз.",
    "camera_open_failed": "Не вдалося відкрити камеру. Перевірте підключення та дозволи.",
    "camera_lost": "Втрачено з’єднання з камерою. Перевірте камеру й запустіть знову.",
    "processing_error": "Помилка обробки зображення. Запустіть керування знову.",
    "tracking_paused": "Відстеження призупинено. Повторіть точку, щоб продовжити.",
    "preview_failed": "Не вдалося показати зображення камери",
    "help_text": (
        "Інструкція:\n"
        "• Рух голови — плавне переміщення курсора\n"
        "• Сильний нахил голови — автопереміщення до краю екрана (без калібрування)\n"
        "• Кліпання лівим оком — лівий клік\n"
        "• Утримання лівого ока (≥ 0,8 с) — подвійний клік\n"
        "• Коротке кліпання правим оком — правий клік\n"
        "• Праве око заплющене + легке підняття/опускання голови — прокручування "
        "вгору/вниз, поки око заплющене (курсор стоїть на місці)\n"
        "• Заплющення обох очей (> 1,5 с) — голосовий асистент\n"
        "• 4 швидких кліпання — зупинка / пауза відстеження\n"
        "\n"
        "Голосові команди (після сигналу «Слухаю команду», близько 5 с на фразу):\n"
        "• «Шукай …» / «Знайди …» — пошук у Google\n"
        "• «Ютуб» — відкриває YouTube\n"
        "• «Браузер» / «Інтернет» — відкриває Google у браузері\n"
        "• «Закрий / Сховай / Вимкни клавіатуру» — закриває екранну клавіатуру\n"
        "• «Відкрий / Увімкни клавіатуру», «Клавіатура» — відкриває екранну клавіатуру\n"
        "• «Зміни мову» — перемикає розкладку клавіатури\n"
        "• «Перемкни», «Зміни вікно», «Наступне вікно» — перемикає вікно (Alt+Tab)\n"
        "• «Робочий стіл» / «Згорни» — показує робочий стіл (Win+D)\n"
        "• «Блокнот» — відкриває Блокнот\n"
        "• «Калькулятор» — відкриває Калькулятор\n"
        "Інша команда: асистент повторить, що розпізнав.\n"
        "Екранну клавіатуру можна перемістити: перетягніть верхню смужку мишею або "
        "клікніть по смужці, перемістіть курсор на нове місце й клікніть ще раз."
    ),
    "no_valid_image": "Немає коректного зображення з камери",
    "no_new_frames": "Немає нових кадрів з камери",
    "preview_indicators": "Камера: {camera}  ·  {face}\nВідстеження: {tracking}  ·  FPS: {fps:.1f}",
    "camera_on": "Активна",
    "camera_off": "Неактивна",
    "face_found": "Обличчя виявлено",
    "face_missing": "Обличчя не виявлено",
    "tracking_on": "Активне",
    "tracking_off": "Призупинено",
    "show_landmarks": "Показувати точки обличчя",
    "calib_window_title": "Калібрування курсора — рухи голови",
    "calib_intro": "Калібрування допоможе підлаштувати рух курсора під рухи вашої голови.",
    "calib_intro_status": (
        "Після початку курсор зупиниться, а 5 точок пройдуть автоматично — "
        "нічого натискати не потрібно. Дивіться на жовту точку й спрямовуйте голову туди."
    ),
    "instr_0": "Розташуйте голову в зручному нейтральному положенні.",
    "instr_1": "Зручно поверніть або нахиліть голову вліво.",
    "instr_2": "Зручно поверніть або нахиліть голову вправо.",
    "instr_3": "Зручно спрямуйте голову вгору.",
    "instr_4": "Зручно спрямуйте голову вниз.",
    "name_0": "Центр",
    "name_1": "Ліворуч",
    "name_2": "Праворуч",
    "name_3": "Угору",
    "name_4": "Униз",
    "hint_1": "Поверніть голову ще більше вліво.",
    "hint_2": "Поверніть голову ще більше вправо.",
    "hint_3": "Підніміть голову ще вище.",
    "hint_4": "Опустіть голову ще нижче.",
    "btn_next": "Далі",
    "btn_previous": "Попередня точка",
    "btn_repeat_point": "Повторити точку",
    "btn_save_calibration": "Зберегти калібрування",
    "btn_cancel": "Скасувати",
    "btn_collect": "Зібрати дані",
    "btn_finish": "Завершити",
    "wait_for_camera_stop": "Зачекайте на зупинку камери та спробуйте ще раз.",
    "point_heading": "Точка {number}/5 — {name}",
    "auto_collect_hint": " Збір почнеться автоматично.",
    "head_not_eyes": "Рухайте головою, а не лише очима. Курсор зупинено на час вимірювання.",
    "camera_not_ready": "Камера ще не готова. Спробуйте ще раз.",
    "take_pose": "Прийміть положення. Збір почнеться за мить…",
    "collect_countdown": "{instruction} Збір через {seconds:.1f} с…",
    "no_face_head": "Обличчя не виявлено. Розташуйте голову в полі зору камери.",
    "then_hold": " Потім утримуйте положення.",
    "point_saved": "Точку збережено. ",
    "computing": "Обчислюю калібрування…",
    "next_soon": "Зараз почнеться наступна точка.",
    "samples_progress": "Вибірки: {count}/{total}. Очікую стабільне положення.",
    "calib_done_heading": "Калібрування завершено — перевірте рух курсора",
    "calib_done_text": (
        "Рухайте головою та перевірте охоплення курсора. Збережіть результат або повторіть калібрування."
    ),
    "calib_done_status": (
        "Попередній перегляд не змінює збережений файл. Скасування поверне попередні налаштування."
    ),
    "cursor_released": " Курсор розблоковано — виберіть «Повторити точку».",
    "no_stable": "Немає стабільних вимірювань. Перевірте камеру та повторіть точку.",
    "no_frames": "Немає нових кадрів. Перевірте камеру або повторіть точку.",
    "save_failed": (
        "Не вдалося зберегти калібрування. Повернено попередні налаштування. "
        "Спробуйте ще раз або скасуйте."
    ),
    "restore_failed": "Не вдалося видалити збережене калібрування. Перевірте права доступу.",
    "err_invalid_values": "Недопустимі значення калібрування. Повторіть вимірювання.",
    "err_range": "Діапазон руху замалий або напрямки переплутані. Повторіть потрібну точку.",
    "err_no_position": "Немає коректного положення голови або розмірів екрана.",
    "err_unknown_point": "Невідома точка калібрування.",
    "err_missing_points": "Бракує стабільних вимірювань. Пройдіть усі п’ять точок.",
    "err_nothing_to_save": "Немає коректного калібрування для збереження.",
    "stab_title": "Тест стабільності курсора",
    "stab_stage": "Етап {number}/{total}: {title}",
    "stab_position_title": "Розташуйте голову перед камерою",
    "stab_position_text": (
        "Розташуйте голову так, щоб точка була в зеленій рамці, і утримуйте 1 секунду. "
        "Курсор зупинено, наступні етапи ввімкнуться самі."
    ),
    "stab_amplitude_title": "Максимальна амплітуда руху",
    "stab_amplitude_text": (
        "Рухайте головою в крайні положення: ліворуч, праворуч, угору, униз. "
        "Вимірювання триватиме {seconds:.0f} секунд."
    ),
    "stab_stability_title": "Тест стабільності",
    "stab_stability_text": "Тримайте голову нерухомо {seconds:.0f} секунд. Вимірюю тремтіння.",
    "stab_no_face": "Обличчя не виявлено. Сядьте перед камерою.",
    "stab_amplitude_progress": "Амплітуда: {peak:.3f} | Залишилось: {remaining:.1f} с",
    "stab_samples_progress": "Вибірки: {count} | Залишилось: {remaining:.1f} с",
    "stab_center_hint": "Розташуйте голову по центру (точка в зеленій рамці).",
    "stab_too_few": "Замало даних. Повторіть тест стабільності.",
    "stab_start_failed": "Не вдалося запустити відстеження. Спробуйте ще раз.",
    "stab_fine_mode": "Точний режим (для малих кнопок)",
    "osk_handle": "≡  Перетягніть або клікніть, щоб перемістити",
    "osk_handle_following": "≡  Перемістіть курсор на нове місце й клікніть, щоб відпустити",
    "osk_to_top": "Нагору екрана",
    "osk_to_bottom": "Вниз екрана",
    "key_space": "Пробіл",
    "key_enter": "Enter",
    "key_close": "Закрити",
    "key_shift": "Aa",
    "v_listening": "Слухаю команду",
    "v_timeout": "Час очікування минув",
    "v_not_understood": "Не зрозуміла команду",
    "v_mic_problem": "Проблема з мікрофоном",
    "v_search": "Шукаю в Google: {query}",
    "v_youtube": "Відкриваю YouTube",
    "v_browser": "Запускаю браузер",
    "v_kb_close": "Закриваю клавіатуру",
    "v_kb_open": "Відкриваю екранну клавіатуру",
    "v_kb_language": "Змінюю розкладку клавіатури",
    "v_window": "Перемикаю вікно",
    "v_desktop": "Показую робочий стіл",
    "v_notepad": "Відкриваю блокнот",
    "v_calculator": "Запускаю калькулятор",
    "v_recognized": "Розпізнано: {command}",
}

EN = {
    "app_title": "AeroAssist - Computer control",
    "language_label": "Interface language",
    "start_tracking": "Start control",
    "stop_tracking": "Stop control",
    "stopping_button": "Stopping…",
    "keyboard_button": "On-screen keyboard",
    "status_stopped": "Status: Stopped",
    "status_paused": "Status: Stopped (Paused)",
    "status_starting": "Status: Starting camera…",
    "status_stopping": "Status: Stopping camera…",
    "status_active": "Status: Active (face tracking)",
    "sensitivity": "Cursor sensitivity",
    "smoothing": "Motion smoothing (more = smoother)",
    "dead_zone": "Dead zone (0–10 pixels)",
    "reset_cursor": "Restore default settings",
    "calib_title": "Cursor calibration",
    "calib_active": "Calibration active",
    "calib_none": "Not calibrated",
    "calib_preview": "Calibration active — preview",
    "calib_saved": "Calibration finished — active",
    "calib_restore_failed": "Could not restore the default calibration.",
    "calib_start": "Start calibration",
    "calib_repeat": "Repeat calibration",
    "stability_button": "Stability test (smoothing)",
    "restore_default": "Restore defaults",
    "stability_done": (
        "Test finished{saved}. Sensitivity: {sensitivity:.2f}, "
        "smoothing: {smoothing:.2f}, dead zone: {dead_zone:.1f}px"
    ),
    "not_saved": " (not saved to disk)",
    "voice_start_failed": "Could not start the voice assistant.",
    "voice_error": "Voice assistant error.",
    "camera_inactive": "Camera inactive",
    "camera_starting": "Starting camera…",
    "thread_failed": "Could not start the camera thread. Please try again.",
    "camera_open_failed": "Could not open the camera. Check the connection and permissions.",
    "camera_lost": "Lost connection to the camera. Check the camera and start again.",
    "processing_error": "Image processing error. Start control again.",
    "tracking_paused": "Tracking paused. Repeat the point to resume.",
    "preview_failed": "Could not display the camera preview",
    "help_text": (
        "User guide:\n"
        "• Head movement — smooth cursor movement\n"
        "• Strong head tilt — auto-move to the screen edge (without calibration)\n"
        "• Blink the left eye — left click\n"
        "• Hold the left eye closed (≥ 0.8 s) — double click\n"
        "• Short blink of the right eye — right click\n"
        "• Right eye closed + slightly raise/lower the head — scroll up/down while the "
        "eye stays closed (the cursor stays in place)\n"
        "• Close both eyes (> 1.5 s) — voice assistant\n"
        "• 4 fast blinks — stop / pause tracking\n"
        "\n"
        "Voice commands (after the “Listening for a command” beep, about 5 s to speak):\n"
        "• “Search …” / “Find …” — Google search\n"
        "• “YouTube” — opens YouTube\n"
        "• “Browser” / “Internet” — opens Google in the browser\n"
        "• “Close / Hide keyboard” — closes the on-screen keyboard\n"
        "• “Open keyboard”, “Keyboard” — opens the on-screen keyboard\n"
        "• “Change language” — switches the keyboard layout\n"
        "• “Switch window”, “Next window” — switches window (Alt+Tab)\n"
        "• “Desktop” / “Minimize” — shows the desktop (Win+D)\n"
        "• “Notepad” — opens Notepad\n"
        "• “Calculator” — opens Calculator\n"
        "Any other command: the assistant repeats what it recognized.\n"
        "The on-screen keyboard can be moved: drag its top bar with the mouse, or click the "
        "bar, move the cursor to the new spot and click again."
    ),
    "no_valid_image": "No valid image from the camera",
    "no_new_frames": "No new frames from the camera",
    "preview_indicators": "Camera: {camera}  ·  {face}\nTracking: {tracking}  ·  FPS: {fps:.1f}",
    "camera_on": "Active",
    "camera_off": "Inactive",
    "face_found": "Face detected",
    "face_missing": "No face detected",
    "tracking_on": "Active",
    "tracking_off": "Paused",
    "show_landmarks": "Show face landmarks",
    "calib_window_title": "Cursor calibration — head movements",
    "calib_intro": "Calibration fits the cursor movement to your head movements.",
    "calib_intro_status": (
        "After you start, the cursor freezes and the 5 points run automatically — "
        "no clicking needed. Look at the yellow dot and point your head there."
    ),
    "instr_0": "Place your head in a comfortable, neutral position.",
    "instr_1": "Turn or tilt your head comfortably to the left.",
    "instr_2": "Turn or tilt your head comfortably to the right.",
    "instr_3": "Point your head comfortably up.",
    "instr_4": "Point your head comfortably down.",
    "name_0": "Center",
    "name_1": "Left",
    "name_2": "Right",
    "name_3": "Up",
    "name_4": "Down",
    "hint_1": "Turn your head further to the left.",
    "hint_2": "Turn your head further to the right.",
    "hint_3": "Raise your head higher.",
    "hint_4": "Lower your head further.",
    "btn_next": "Next",
    "btn_previous": "Previous point",
    "btn_repeat_point": "Repeat point",
    "btn_save_calibration": "Save calibration",
    "btn_cancel": "Cancel",
    "btn_collect": "Collect samples",
    "btn_finish": "Finish",
    "wait_for_camera_stop": "Wait for the camera to stop and try again.",
    "point_heading": "Point {number}/5 — {name}",
    "auto_collect_hint": " Collection starts by itself.",
    "head_not_eyes": "Move your head, not just your eyes. The cursor is frozen while measuring.",
    "camera_not_ready": "The camera is not ready yet. Please try again.",
    "take_pose": "Take the pose. Collection starts in a moment…",
    "collect_countdown": "{instruction} Collecting in {seconds:.1f} s…",
    "no_face_head": "No face detected. Keep your head in the camera view.",
    "then_hold": " Then hold the position.",
    "point_saved": "Point saved. ",
    "computing": "Calculating calibration…",
    "next_soon": "The next point starts shortly.",
    "samples_progress": "Samples: {count}/{total}. Waiting for a steady position.",
    "calib_done_heading": "Calibration finished — check the cursor movement",
    "calib_done_text": (
        "Move your head and check the cursor reach. Save the result or repeat the calibration."
    ),
    "calib_done_status": (
        "The preview does not change the saved file. Cancelling restores the previous settings."
    ),
    "cursor_released": " Cursor released — choose “Repeat point”.",
    "no_stable": "No stable measurements. Check the camera and repeat the point.",
    "no_frames": "No new frames. Check the camera or repeat the point.",
    "save_failed": (
        "Could not save the calibration. The previous settings were restored. Try again or cancel."
    ),
    "restore_failed": "Could not delete the saved calibration. Check permissions.",
    "err_invalid_values": "Invalid calibration values. Repeat the measurements.",
    "err_range": "The movement range is too small or the directions are reversed. Repeat that point.",
    "err_no_position": "No valid head position or screen size.",
    "err_unknown_point": "Unknown calibration point.",
    "err_missing_points": "Stable measurements are missing. Complete all five points.",
    "err_nothing_to_save": "There is no valid calibration to save.",
    "stab_title": "Cursor stability test",
    "stab_stage": "Step {number}/{total}: {title}",
    "stab_position_title": "Place your head in front of the camera",
    "stab_position_text": (
        "Place your head so the dot is inside the green frame and hold for 1 second. "
        "The cursor is frozen and the next steps start by themselves."
    ),
    "stab_amplitude_title": "Maximum movement range",
    "stab_amplitude_text": (
        "Move your head to the extremes: left, right, up, down. "
        "The measurement takes {seconds:.0f} seconds."
    ),
    "stab_stability_title": "Stability test",
    "stab_stability_text": "Hold your head still for {seconds:.0f} seconds. Measuring tremor.",
    "stab_no_face": "No face detected. Sit in front of the camera.",
    "stab_amplitude_progress": "Range: {peak:.3f} | Remaining: {remaining:.1f}s",
    "stab_samples_progress": "Samples: {count} | Remaining: {remaining:.1f}s",
    "stab_center_hint": "Center your head (dot inside the green frame).",
    "stab_too_few": "Too few samples. Repeat the stability test.",
    "stab_start_failed": "Could not start tracking. Please try again.",
    "stab_fine_mode": "Precision mode (for small buttons)",
    "osk_handle": "≡  Drag, or click to move",
    "osk_handle_following": "≡  Move the cursor to the new spot and click to drop",
    "osk_to_top": "To the top of the screen",
    "osk_to_bottom": "To the bottom of the screen",
    "key_space": "Space",
    "key_enter": "Enter",
    "key_close": "Close",
    "key_shift": "Aa",
    "v_listening": "Listening for a command",
    "v_timeout": "Timed out waiting for speech",
    "v_not_understood": "Sorry, I did not understand",
    "v_mic_problem": "Microphone problem",
    "v_search": "Searching Google for {query}",
    "v_youtube": "Opening YouTube",
    "v_browser": "Opening the browser",
    "v_kb_close": "Closing the keyboard",
    "v_kb_open": "Opening the on-screen keyboard",
    "v_kb_language": "Changing the keyboard layout",
    "v_window": "Switching window",
    "v_desktop": "Showing the desktop",
    "v_notepad": "Opening Notepad",
    "v_calculator": "Opening Calculator",
    "v_recognized": "Recognized: {command}",
}

# --- settings window, eye calibration, setup wizard, tray (added in 1.0) ---
PL.update(
    {
        "settings_button": "Ustawienia…",
        "settings_title": "Ustawienia",
        "sec_camera": "Kamera i ekran",
        "camera_label": "Kamera",
        "camera_item": "Kamera {index}",
        "camera_detect": "Wykryj kamery",
        "camera_detecting": "Szukam kamer…",
        "camera_none_found": "Nie znaleziono kamery.",
        "camera_stop_first": "Zatrzymaj sterowanie, aby wykryć kamery.",
        "camera_restart_hint": "Zmiana kamery działa od następnego uruchomienia sterowania.",
        "monitor_label": "Ekran sterowany głową",
        "monitor_primary": "Główny ekran",
        "monitor_all": "Wszystkie ekrany",
        "monitor_item": "Ekran {description}",
        "sec_gestures": "Gesty oczu",
        "eye_gestures": "Gesty oczu włączone (kliknięcia, przewijanie, asystent, pauza)",
        "double_click_hold": "Przytrzymanie lewego oka dla podwójnego kliku: {value:.1f} s",
        "assistant_hold": "Zamknięcie obu oczu dla asystenta głosowego: {value:.1f} s",
        "scroll_speed": "Szybkość przewijania: {value:.1f}×",
        "eye_calibration_button": "Skalibruj oczy",
        "eye_threshold_auto": "Próg mrugnięcia: automatyczny",
        "eye_threshold_value": "Próg mrugnięcia: {value:.3f} (zmierzony)",
        "eye_threshold_reset": "Przywróć automatyczny",
        "sec_dwell": "Klik przez zatrzymanie kursora",
        "dwell_enabled": "Klikaj, gdy kursor stoi nieruchomo",
        "dwell_seconds": "Czas zatrzymania: {value:.1f} s",
        "dwell_radius": "Promień nieruchomości: {value:.0f} px",
        "sec_system": "System",
        "autostart": "Uruchamiaj z Windows (od razu w zasobniku)",
        "close_to_tray": "Zamknięcie okna chowa program do zasobnika",
        "autostart_failed": "Nie udało się zmienić autostartu.",
        "hotkey_info": "Awaryjny skrót (pauza/wznowienie z dowolnego programu): {hotkey}",
        "hotkey_failed": "Skrót {hotkey} jest zajęty przez inny program.",
        "version_info": "AeroAssist {version}",
        "run_setup": "Uruchom kreator ponownie",
        "btn_close": "Zamknij",
        "eye_title": "Kalibracja oczu",
        "eye_wait_text": "Za {seconds:.0f} s zacznie się pomiar. Usiądź wygodnie i patrz w kamerę.",
        "eye_phase_open": "1/2: Patrz w kamerę, oczy szeroko otwarte ({seconds:.0f} s)",
        "eye_phase_closed": "2/2: Zamknij oczy do drugiego sygnału dźwiękowego ({seconds:.0f} s)",
        "eye_result": (
            "Gotowe. Oczy otwarte: {open:.3f}, zamknięte: {closed:.3f}, "
            "próg mrugnięcia: {threshold:.3f}."
        ),
        "eye_btn_start": "Zacznij teraz",
        "eye_btn_save": "Zapisz",
        "eye_btn_retry": "Powtórz",
        "eye_no_face": "Nie wykryto twarzy. Patrz w kamerę.",
        "eye_err_open_samples": "Za mało pomiarów z otwartymi oczami. Patrz w kamerę i powtórz.",
        "eye_err_closed_samples": (
            "Za mało pomiarów z zamkniętymi oczami. Powtórz i zamknij oczy do sygnału."
        ),
        "eye_err_gap": (
            "Nie widać różnicy między oczami otwartymi i zamkniętymi. "
            "Popraw oświetlenie, usuń odblaski i powtórz."
        ),
        "wiz_title": "Kreator pierwszego uruchomienia",
        "wiz_step": "Krok {number}/{total}",
        "wiz_welcome_title": "Witaj w AeroAssist",
        "wiz_welcome_text": (
            "Ten kreator pomoże ustawić kamerę i kalibrację. Każdy krok można pominąć "
            "i wrócić do niego w Ustawieniach."
        ),
        "wiz_camera_title": "Kamera",
        "wiz_camera_text": (
            "Wybierz kamerę, którą AeroAssist ma śledzić. "
            "Kliknij „Wykryj kamery”, jeśli masz więcej niż jedną."
        ),
        "wiz_eyes_title": "Kalibracja oczu",
        "wiz_eyes_text": (
            "Zmierzymy, jak wyglądają Twoje oczy otwarte i zamknięte, "
            "aby mrugnięcia były rozpoznawane dokładnie."
        ),
        "wiz_eyes_done": "Oczy skalibrowane.",
        "wiz_eyes_todo": "Oczy nie zostały jeszcze skalibrowane.",
        "wiz_cursor_title": "Kalibracja kursora",
        "wiz_cursor_text": (
            "Pokażesz głową pięć pozycji, aby kursor sięgał całego ekranu przy wygodnym ruchu."
        ),
        "wiz_cursor_done": "Kursor skalibrowany.",
        "wiz_cursor_todo": "Kursor nie został jeszcze skalibrowany.",
        "wiz_done_title": "Gotowe!",
        "wiz_done_text": (
            "Uruchom sterowanie przyciskiem w głównym oknie. Awaryjny skrót {hotkey} wstrzymuje "
            "i wznawia sterowanie z dowolnego programu. Program działa też w zasobniku "
            "systemowym (ikona przy zegarze)."
        ),
        "wiz_back": "Wstecz",
        "tray_show": "Pokaż okno",
        "tray_voice": "Asystent głosowy",
        "tray_exit": "Zakończ program",
        "already_running": "AeroAssist jest już uruchomiony. Sprawdź ikonę w zasobniku systemowym.",
    }
)

RU.update(
    {
        "settings_button": "Настройки…",
        "settings_title": "Настройки",
        "sec_camera": "Камера и экран",
        "camera_label": "Камера",
        "camera_item": "Камера {index}",
        "camera_detect": "Найти камеры",
        "camera_detecting": "Ищу камеры…",
        "camera_none_found": "Камера не найдена.",
        "camera_stop_first": "Остановите управление, чтобы найти камеры.",
        "camera_restart_hint": "Смена камеры действует со следующего запуска управления.",
        "monitor_label": "Экран, которым управляет голова",
        "monitor_primary": "Основной экран",
        "monitor_all": "Все экраны",
        "monitor_item": "Экран {description}",
        "sec_gestures": "Жесты глазами",
        "eye_gestures": "Жесты глазами включены (клики, прокрутка, ассистент, пауза)",
        "double_click_hold": "Удержание левого глаза для двойного клика: {value:.1f} с",
        "assistant_hold": "Закрытие обоих глаз для голосового ассистента: {value:.1f} с",
        "scroll_speed": "Скорость прокрутки: {value:.1f}×",
        "eye_calibration_button": "Откалибровать глаза",
        "eye_threshold_auto": "Порог моргания: автоматический",
        "eye_threshold_value": "Порог моргания: {value:.3f} (измерен)",
        "eye_threshold_reset": "Вернуть автоматический",
        "sec_dwell": "Клик по зависанию курсора",
        "dwell_enabled": "Кликать, когда курсор неподвижен",
        "dwell_seconds": "Время неподвижности: {value:.1f} с",
        "dwell_radius": "Радиус неподвижности: {value:.0f} px",
        "sec_system": "Система",
        "autostart": "Запускать с Windows (сразу в трее)",
        "close_to_tray": "Закрытие окна прячет программу в трей",
        "autostart_failed": "Не удалось изменить автозапуск.",
        "hotkey_info": "Аварийное сочетание (пауза/возобновление из любой программы): {hotkey}",
        "hotkey_failed": "Сочетание {hotkey} занято другой программой.",
        "version_info": "AeroAssist {version}",
        "run_setup": "Запустить мастер снова",
        "btn_close": "Закрыть",
        "eye_title": "Калибровка глаз",
        "eye_wait_text": "Через {seconds:.0f} с начнётся измерение. Сядьте удобно и смотрите в камеру.",
        "eye_phase_open": "1/2: Смотрите в камеру, глаза широко открыты ({seconds:.0f} с)",
        "eye_phase_closed": "2/2: Закройте глаза до второго звукового сигнала ({seconds:.0f} с)",
        "eye_result": (
            "Готово. Глаза открыты: {open:.3f}, закрыты: {closed:.3f}, "
            "порог моргания: {threshold:.3f}."
        ),
        "eye_btn_start": "Начать сейчас",
        "eye_btn_save": "Сохранить",
        "eye_btn_retry": "Повторить",
        "eye_no_face": "Лицо не обнаружено. Смотрите в камеру.",
        "eye_err_open_samples": "Мало измерений с открытыми глазами. Смотрите в камеру и повторите.",
        "eye_err_closed_samples": (
            "Мало измерений с закрытыми глазами. Повторите и закройте глаза до сигнала."
        ),
        "eye_err_gap": (
            "Не видна разница между открытыми и закрытыми глазами. "
            "Улучшите освещение, уберите блики и повторите."
        ),
        "wiz_title": "Мастер первого запуска",
        "wiz_step": "Шаг {number}/{total}",
        "wiz_welcome_title": "Добро пожаловать в AeroAssist",
        "wiz_welcome_text": (
            "Этот мастер настроит язык, камеру и калибровку. Любой шаг можно пропустить "
            "и вернуться к нему в Настройках."
        ),
        "wiz_camera_title": "Камера",
        "wiz_camera_text": (
            "Выберите камеру, за которой будет следить AeroAssist. "
            "Нажмите «Найти камеры», если их несколько."
        ),
        "wiz_eyes_title": "Калибровка глаз",
        "wiz_eyes_text": (
            "Мы измерим, как выглядят ваши глаза открытыми и закрытыми, "
            "чтобы моргания распознавались точно."
        ),
        "wiz_eyes_done": "Глаза откалиброваны.",
        "wiz_eyes_todo": "Глаза ещё не откалиброваны.",
        "wiz_cursor_title": "Калибровка курсора",
        "wiz_cursor_text": (
            "Вы покажете головой пять положений, чтобы курсор достигал всего экрана "
            "при удобном движении."
        ),
        "wiz_cursor_done": "Курсор откалиброван.",
        "wiz_cursor_todo": "Курсор ещё не откалиброван.",
        "wiz_done_title": "Готово!",
        "wiz_done_text": (
            "Запустите управление кнопкой в главном окне. Аварийное сочетание {hotkey} "
            "приостанавливает и возобновляет управление из любой программы. Программа "
            "работает и в системном трее (значок у часов)."
        ),
        "wiz_back": "Назад",
        "tray_show": "Показать окно",
        "tray_voice": "Голосовой ассистент",
        "tray_exit": "Выйти из программы",
        "already_running": "AeroAssist уже запущен. Проверьте значок в системном трее.",
    }
)

UK.update(
    {
        "settings_button": "Налаштування…",
        "settings_title": "Налаштування",
        "sec_camera": "Камера й екран",
        "camera_label": "Камера",
        "camera_item": "Камера {index}",
        "camera_detect": "Знайти камери",
        "camera_detecting": "Шукаю камери…",
        "camera_none_found": "Камеру не знайдено.",
        "camera_stop_first": "Зупиніть керування, щоб знайти камери.",
        "camera_restart_hint": "Зміна камери діє з наступного запуску керування.",
        "monitor_label": "Екран, яким керує голова",
        "monitor_primary": "Основний екран",
        "monitor_all": "Усі екрани",
        "monitor_item": "Екран {description}",
        "sec_gestures": "Жести очима",
        "eye_gestures": "Жести очима ввімкнено (кліки, прокручування, асистент, пауза)",
        "double_click_hold": "Утримання лівого ока для подвійного кліку: {value:.1f} с",
        "assistant_hold": "Заплющення обох очей для голосового асистента: {value:.1f} с",
        "scroll_speed": "Швидкість прокручування: {value:.1f}×",
        "eye_calibration_button": "Відкалібрувати очі",
        "eye_threshold_auto": "Поріг кліпання: автоматичний",
        "eye_threshold_value": "Поріг кліпання: {value:.3f} (виміряно)",
        "eye_threshold_reset": "Повернути автоматичний",
        "sec_dwell": "Клік за зависанням курсора",
        "dwell_enabled": "Клікати, коли курсор нерухомий",
        "dwell_seconds": "Час нерухомості: {value:.1f} с",
        "dwell_radius": "Радіус нерухомості: {value:.0f} px",
        "sec_system": "Система",
        "autostart": "Запускати з Windows (одразу в треї)",
        "close_to_tray": "Закриття вікна ховає програму в трей",
        "autostart_failed": "Не вдалося змінити автозапуск.",
        "hotkey_info": "Аварійне поєднання (пауза/відновлення з будь-якої програми): {hotkey}",
        "hotkey_failed": "Поєднання {hotkey} зайняте іншою програмою.",
        "version_info": "AeroAssist {version}",
        "run_setup": "Запустити майстер знову",
        "btn_close": "Закрити",
        "eye_title": "Калібрування очей",
        "eye_wait_text": "Через {seconds:.0f} с почнеться вимірювання. Сядьте зручно й дивіться в камеру.",
        "eye_phase_open": "1/2: Дивіться в камеру, очі широко розплющені ({seconds:.0f} с)",
        "eye_phase_closed": "2/2: Заплющте очі до другого звукового сигналу ({seconds:.0f} с)",
        "eye_result": (
            "Готово. Очі розплющені: {open:.3f}, заплющені: {closed:.3f}, "
            "поріг кліпання: {threshold:.3f}."
        ),
        "eye_btn_start": "Почати зараз",
        "eye_btn_save": "Зберегти",
        "eye_btn_retry": "Повторити",
        "eye_no_face": "Обличчя не виявлено. Дивіться в камеру.",
        "eye_err_open_samples": "Замало вимірювань із розплющеними очима. Дивіться в камеру й повторіть.",
        "eye_err_closed_samples": (
            "Замало вимірювань із заплющеними очима. Повторіть і заплющте очі до сигналу."
        ),
        "eye_err_gap": (
            "Не видно різниці між розплющеними й заплющеними очима. "
            "Покращте освітлення, приберіть відблиски та повторіть."
        ),
        "wiz_title": "Майстер першого запуску",
        "wiz_step": "Крок {number}/{total}",
        "wiz_welcome_title": "Ласкаво просимо до AeroAssist",
        "wiz_welcome_text": (
            "Цей майстер налаштує мову, камеру й калібрування. Будь-який крок можна пропустити "
            "та повернутися до нього в Налаштуваннях."
        ),
        "wiz_camera_title": "Камера",
        "wiz_camera_text": (
            "Виберіть камеру, за якою стежитиме AeroAssist. "
            "Натисніть «Знайти камери», якщо їх кілька."
        ),
        "wiz_eyes_title": "Калібрування очей",
        "wiz_eyes_text": (
            "Ми виміряємо, як виглядають ваші очі розплющеними та заплющеними, "
            "щоб кліпання розпізнавалися точно."
        ),
        "wiz_eyes_done": "Очі відкалібровано.",
        "wiz_eyes_todo": "Очі ще не відкалібровано.",
        "wiz_cursor_title": "Калібрування курсора",
        "wiz_cursor_text": (
            "Ви покажете головою п’ять положень, щоб курсор сягав усього екрана за зручного руху."
        ),
        "wiz_cursor_done": "Курсор відкалібровано.",
        "wiz_cursor_todo": "Курсор ще не відкалібровано.",
        "wiz_done_title": "Готово!",
        "wiz_done_text": (
            "Запустіть керування кнопкою в головному вікні. Аварійне поєднання {hotkey} "
            "призупиняє й відновлює керування з будь-якої програми. Програма працює "
            "і в системному треї (значок біля годинника)."
        ),
        "wiz_back": "Назад",
        "tray_show": "Показати вікно",
        "tray_voice": "Голосовий асистент",
        "tray_exit": "Вийти з програми",
        "already_running": "AeroAssist уже запущено. Перевірте значок у системному треї.",
    }
)

EN.update(
    {
        "settings_button": "Settings…",
        "settings_title": "Settings",
        "sec_camera": "Camera and screen",
        "camera_label": "Camera",
        "camera_item": "Camera {index}",
        "camera_detect": "Detect cameras",
        "camera_detecting": "Looking for cameras…",
        "camera_none_found": "No camera found.",
        "camera_stop_first": "Stop control to detect cameras.",
        "camera_restart_hint": "A camera change applies the next time control starts.",
        "monitor_label": "Screen controlled by the head",
        "monitor_primary": "Primary screen",
        "monitor_all": "All screens",
        "monitor_item": "Screen {description}",
        "sec_gestures": "Eye gestures",
        "eye_gestures": "Eye gestures on (clicks, scrolling, assistant, pause)",
        "double_click_hold": "Hold the left eye for a double click: {value:.1f} s",
        "assistant_hold": "Close both eyes for the voice assistant: {value:.1f} s",
        "scroll_speed": "Scroll speed: {value:.1f}×",
        "eye_calibration_button": "Calibrate eyes",
        "eye_threshold_auto": "Blink threshold: automatic",
        "eye_threshold_value": "Blink threshold: {value:.3f} (measured)",
        "eye_threshold_reset": "Back to automatic",
        "sec_dwell": "Click by holding the cursor still",
        "dwell_enabled": "Click when the cursor stays still",
        "dwell_seconds": "Hold time: {value:.1f} s",
        "dwell_radius": "Stillness radius: {value:.0f} px",
        "sec_system": "System",
        "autostart": "Start with Windows (straight to the tray)",
        "close_to_tray": "Closing the window hides the program in the tray",
        "autostart_failed": "Could not change the autostart setting.",
        "hotkey_info": "Emergency hotkey (pause/resume from any program): {hotkey}",
        "hotkey_failed": "The hotkey {hotkey} is used by another program.",
        "version_info": "AeroAssist {version}",
        "run_setup": "Run the setup wizard again",
        "btn_close": "Close",
        "eye_title": "Eye calibration",
        "eye_wait_text": "Measuring starts in {seconds:.0f} s. Sit comfortably and look at the camera.",
        "eye_phase_open": "1/2: Look at the camera with your eyes wide open ({seconds:.0f} s)",
        "eye_phase_closed": "2/2: Close your eyes until the second beep ({seconds:.0f} s)",
        "eye_result": (
            "Done. Eyes open: {open:.3f}, closed: {closed:.3f}, blink threshold: {threshold:.3f}."
        ),
        "eye_btn_start": "Start now",
        "eye_btn_save": "Save",
        "eye_btn_retry": "Repeat",
        "eye_no_face": "No face detected. Look at the camera.",
        "eye_err_open_samples": "Too few measurements with open eyes. Look at the camera and repeat.",
        "eye_err_closed_samples": (
            "Too few measurements with closed eyes. Repeat and keep your eyes closed until the beep."
        ),
        "eye_err_gap": (
            "No visible difference between open and closed eyes. "
            "Improve the lighting, remove glare and repeat."
        ),
        "wiz_title": "First-run setup",
        "wiz_step": "Step {number}/{total}",
        "wiz_welcome_title": "Welcome to AeroAssist",
        "wiz_welcome_text": (
            "This wizard sets up the language, camera and calibration. Any step can be "
            "skipped and done later in Settings."
        ),
        "wiz_camera_title": "Camera",
        "wiz_camera_text": (
            "Choose the camera AeroAssist should track. "
            "Click “Detect cameras” if you have more than one."
        ),
        "wiz_eyes_title": "Eye calibration",
        "wiz_eyes_text": (
            "We measure how your eyes look open and closed, "
            "so that blinks are recognized accurately."
        ),
        "wiz_eyes_done": "Eyes calibrated.",
        "wiz_eyes_todo": "Eyes are not calibrated yet.",
        "wiz_cursor_title": "Cursor calibration",
        "wiz_cursor_text": (
            "You show five head positions so that the cursor reaches the whole screen "
            "with a comfortable movement."
        ),
        "wiz_cursor_done": "Cursor calibrated.",
        "wiz_cursor_todo": "The cursor is not calibrated yet.",
        "wiz_done_title": "All set!",
        "wiz_done_text": (
            "Start control with the button in the main window. The emergency hotkey {hotkey} "
            "pauses and resumes control from any program. The program also runs in the "
            "system tray (icon near the clock)."
        ),
        "wiz_back": "Back",
        "tray_show": "Show window",
        "tray_voice": "Voice assistant",
        "tray_exit": "Quit program",
        "already_running": "AeroAssist is already running. Look for its icon in the system tray.",
    }
)

PL.update(
    {
        "tutorial_button": "Samouczek",
        "tut_title": "Samouczek AeroAssist",
        "tut_try": "Wypróbuj teraz…",
        "tut_ok": "Świetnie! ✔",
        "tut_skip": "Pomiń",
        "tut_no_face": "Nie widzę Twojej twarzy. Usiądź przed kamerą.",
        "tut_practice_note": "Tryb ćwiczeń: kliknięcia i przewijanie nie działają naprawdę. Kursor jest ograniczony do tego okna.",
        "tut_cursor_title": "Ruch kursora",
        "tut_cursor_text": "Kursor podąża za Twoim nosem. Poruszaj głową w lewo, w prawo, w górę i w dół.",
        "tut_click_title": "Lewy klik",
        "tut_click_text": "Mrugnij na chwilę samym lewym okiem (prawe zostaje otwarte).",
        "tut_double_title": "Podwójny klik",
        "tut_double_text": "Zamknij lewe oko i trzymaj je ponad 1 sekundę, potem otwórz.",
        "tut_right_title": "Prawy klik",
        "tut_right_text": "Mrugnij krótko samym prawym okiem.",
        "tut_scroll_title": "Przewijanie",
        "tut_scroll_text": "Zamknij prawe oko i trzymając je zamknięte, unieś lub opuść głowę. Kursor stoi w miejscu.",
        "tut_voice_title": "Asystent głosowy",
        "tut_voice_text": "Zamknij oba oczy na ponad 2 sekundy. W prawdziwej pracy usłyszysz sygnał i powiesz polecenie.",
        "tut_pause_title": "Pauza śledzenia",
        "tut_pause_text": "Mrugnij 4 razy obiema oczami szybko, jedno po drugim. Śledzenie zatrzyma się. Zawsze możesz też użyć skrótu Ctrl+Shift+F9.",
        "tut_done_title": "To już wszystko!",
        "tut_done_text": "Samouczek możesz powtórzyć w każdej chwili przyciskiem „Samouczek”. Lista gestów i poleceń głosowych jest w instrukcji w głównym oknie.",
        "wiz_tutorial_title": "Samouczek",
        "wiz_tutorial_text": "Krótki trening: wypróbujesz każdy gest (ruch, kliknięcia, przewijanie, asystent, pauza) bez ryzyka kliknięcia czegokolwiek naprawdę.",
    }
)

RU.update(
    {
        "tutorial_button": "Обучение",
        "tut_title": "Обучение AeroAssist",
        "tut_try": "Попробуйте сейчас…",
        "tut_ok": "Отлично! ✔",
        "tut_skip": "Пропустить",
        "tut_no_face": "Не вижу ваше лицо. Сядьте перед камерой.",
        "tut_practice_note": "Режим тренировки: клики и прокрутка не выполняются по-настоящему. Курсор ограничен этим окном.",
        "tut_cursor_title": "Движение курсора",
        "tut_cursor_text": "Курсор следует за носом. Двигайте головой влево, вправо, вверх и вниз.",
        "tut_click_title": "Левый клик",
        "tut_click_text": "Коротко моргните одним левым глазом (правый остаётся открытым).",
        "tut_double_title": "Двойной клик",
        "tut_double_text": "Закройте левый глаз и удерживайте дольше секунды, затем откройте.",
        "tut_right_title": "Правый клик",
        "tut_right_text": "Коротко моргните одним правым глазом.",
        "tut_scroll_title": "Прокрутка",
        "tut_scroll_text": "Закройте правый глаз и, не открывая его, приподнимите или опустите голову. Курсор стоит на месте.",
        "tut_voice_title": "Голосовой ассистент",
        "tut_voice_text": "Закройте оба глаза больше чем на 2 секунды. В обычной работе вы услышите сигнал и скажете команду.",
        "tut_pause_title": "Пауза слежения",
        "tut_pause_text": "Быстро моргните обоими глазами 4 раза подряд. Слежение остановится. Всегда можно также нажать Ctrl+Shift+F9.",
        "tut_done_title": "Это всё!",
        "tut_done_text": "Обучение можно повторить в любой момент кнопкой «Обучение». Список жестов и голосовых команд есть в инструкции в главном окне.",
        "wiz_tutorial_title": "Обучение",
        "wiz_tutorial_text": "Короткая тренировка: вы попробуете каждый жест (движение, клики, прокрутка, ассистент, пауза), ничего не нажимая по-настоящему.",
    }
)

UK.update(
    {
        "tutorial_button": "Навчання",
        "tut_title": "Навчання AeroAssist",
        "tut_try": "Спробуйте зараз…",
        "tut_ok": "Чудово! ✔",
        "tut_skip": "Пропустити",
        "tut_no_face": "Не бачу вашого обличчя. Сядьте перед камерою.",
        "tut_practice_note": "Режим тренування: кліки й прокручування не виконуються насправді. Курсор обмежено цим вікном.",
        "tut_cursor_title": "Рух курсора",
        "tut_cursor_text": "Курсор слідує за носом. Рухайте головою вліво, вправо, вгору та вниз.",
        "tut_click_title": "Лівий клік",
        "tut_click_text": "Коротко кліпніть одним лівим оком (праве залишається відкритим).",
        "tut_double_title": "Подвійний клік",
        "tut_double_text": "Заплющте ліве око й тримайте довше за секунду, потім розплющте.",
        "tut_right_title": "Правий клік",
        "tut_right_text": "Коротко кліпніть одним правим оком.",
        "tut_scroll_title": "Прокручування",
        "tut_scroll_text": "Заплющте праве око й, не розплющуючи його, підніміть або опустіть голову. Курсор стоїть на місці.",
        "tut_voice_title": "Голосовий асистент",
        "tut_voice_text": "Заплющте обидва ока більш ніж на 2 секунди. У звичайній роботі ви почуєте сигнал і скажете команду.",
        "tut_pause_title": "Пауза стеження",
        "tut_pause_text": "Швидко кліпніть обома очима 4 рази поспіль. Стеження зупиниться. Завжди можна також натиснути Ctrl+Shift+F9.",
        "tut_done_title": "Це все!",
        "tut_done_text": "Навчання можна повторити будь-коли кнопкою «Навчання». Список жестів і голосових команд є в інструкції в головному вікні.",
        "wiz_tutorial_title": "Навчання",
        "wiz_tutorial_text": "Коротке тренування: ви спробуєте кожен жест (рух, кліки, прокручування, асистент, пауза), нічого не натискаючи насправді.",
    }
)

EN.update(
    {
        "tutorial_button": "Tutorial",
        "tut_title": "AeroAssist tutorial",
        "tut_try": "Try it now…",
        "tut_ok": "Great! ✔",
        "tut_skip": "Skip",
        "tut_no_face": "I cannot see your face. Sit in front of the camera.",
        "tut_practice_note": "Practice mode: clicks and scrolling are not really performed. The cursor is confined to this window.",
        "tut_cursor_title": "Moving the cursor",
        "tut_cursor_text": "The cursor follows your nose. Move your head left, right, up and down.",
        "tut_click_title": "Left click",
        "tut_click_text": "Briefly blink with the left eye only (keep the right eye open).",
        "tut_double_title": "Double click",
        "tut_double_text": "Close the left eye and hold it for more than a second, then open it.",
        "tut_right_title": "Right click",
        "tut_right_text": "Briefly blink with the right eye only.",
        "tut_scroll_title": "Scrolling",
        "tut_scroll_text": "Close the right eye and, keeping it closed, raise or lower your head. The cursor stays in place.",
        "tut_voice_title": "Voice assistant",
        "tut_voice_text": "Close both eyes for more than 2 seconds. In normal use you will hear a beep and say a command.",
        "tut_pause_title": "Pause tracking",
        "tut_pause_text": "Quickly blink with both eyes 4 times in a row. Tracking stops. You can always use Ctrl+Shift+F9 too.",
        "tut_done_title": "That's all!",
        "tut_done_text": "You can repeat the tutorial any time with the “Tutorial” button. The list of gestures and voice commands is in the instructions in the main window.",
        "wiz_tutorial_title": "Tutorial",
        "wiz_tutorial_text": "A short practice: you will try every gesture (movement, clicks, scrolling, assistant, pause) without really clicking anything.",
    }
)

PL.update(
    {
        "tut_practice_note": "Tryb ćwiczeń: prawy klik, przewijanie, asystent i pauza nie działają naprawdę. Lewe mrugnięcie klika normalnie, więc możesz nim naciskać przyciski. Kursor jest ograniczony do tego okna. Klawisz Esc zamyka samouczek.",
        "tut_stuck": "Nie wychodzi? Naciśnij „Pomiń” (mrugnij lewym okiem na przycisku) albo klawisz Esc.",
    }
)

RU.update(
    {
        "tut_practice_note": "Режим тренировки: правый клик, прокрутка, ассистент и пауза не выполняются по-настоящему. Левое моргание кликает как обычно, им можно нажимать кнопки. Курсор ограничен этим окном. Клавиша Esc закрывает обучение.",
        "tut_stuck": "Не получается? Нажмите «Пропустить» (моргните левым глазом на кнопке) или клавишу Esc.",
    }
)

UK.update(
    {
        "tut_practice_note": "Режим тренування: правий клік, прокручування, асистент і пауза не виконуються насправді. Ліве кліпання клікає як зазвичай, ним можна натискати кнопки. Курсор обмежено цим вікном. Клавіша Esc закриває навчання.",
        "tut_stuck": "Не виходить? Натисніть «Пропустити» (кліпніть лівим оком на кнопці) або клавішу Esc.",
    }
)

EN.update(
    {
        "tut_practice_note": "Practice mode: right click, scrolling, the assistant and pause are not really performed. A left wink clicks normally, so you can press buttons with it. The cursor is confined to this window. The Esc key closes the tutorial.",
        "tut_stuck": "Not working? Press “Skip” (wink the left eye over the button) or the Esc key.",
    }
)

PL.update(
    {
        "escape_hint": "Wyjście awaryjne: klawisz Esc lub skrót Ctrl+Shift+F9 zamyka to okno i wyłącza śledzenie."
    }
)

RU.update(
    {
        "escape_hint": "Аварийный выход: клавиша Esc или Ctrl+Shift+F9 закрывает это окно и выключает слежение."
    }
)

UK.update(
    {
        "escape_hint": "Аварійний вихід: клавіша Esc або Ctrl+Shift+F9 закриває це вікно та вимикає стеження."
    }
)

EN.update(
    {
        "escape_hint": "Emergency exit: the Esc key or Ctrl+Shift+F9 closes this window and switches tracking off."
    }
)

TRANSLATIONS = {"pl": PL, "ru": RU, "uk": UK, "en": EN}
