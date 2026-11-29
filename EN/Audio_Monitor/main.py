# Import tkinter for building the graphical desktop window and canvas (Importujemy tkinter do budowy okienka graficznego i płótna rysunkowego)
import tkinter as tk

# Import threading so audio capture runs in the background without freezing the GUI (Importujemy threading, aby przechwytywanie dźwięku działało w tle bez zawieszania okna)
import threading

# Import queue for thread-safe communication between audio thread and GUI thread (Importujemy queue do bezpiecznej wymiany danych między wątkiem audio a wątkiem okna)
import queue

# Import soundcard to access Windows system audio loopback (Importujemy soundcard, aby uzyskać dostęp do przechwytywania dźwięku systemowego w Windows)
import soundcard as sc

# Import numpy for array math, RMS calculation, and value clamping (Importujemy numpy do obliczeń na tablicach, liczenia RMS i ograniczania wartości)
import numpy as np

# Import signal module from scipy for frequency filtering (Importujemy moduł signal ze scipy do filtrowania częstotliwości)
from scipy import signal

# Set audio sample rate in Hz (Ustalamy częstotliwość próbkowania dźwięku w Hz)
SAMPLE_RATE = 44100

# Set number of audio samples per chunk for responsive updates (Ustalamy liczbę próbek audio na paczkę dla płynnych aktualizacji)
CHUNK_SIZE = 1024

# Set minimum displayed decibel value on the scale (Ustalamy minimalną wyświetlaną wartość decybeli na skali)
MIN_DB = -60.0

# Set maximum displayed decibel value on the scale (Ustalamy maksymalną wyświetlaną wartość decybeli na skali)
MAX_DB = 0.0

# Set threshold where yellow caution zone begins (Ustalamy próg, od którego zaczyna się żółta strefa ostrzegawcza)
YELLOW_DB = -18.0

# Set threshold where red "too loud" zone begins (Ustalamy próg, od którego zaczyna się czerwona strefa "za głośno")
RED_DB = -6.0

# Create a thread-safe queue to pass (current_db, peak_db) tuples to the GUI (Tworzymy bezpieczną kolejka do przesyłania par (obecne_db, szczytowe_db) do interfejsu)
level_queue = queue.Queue(maxsize=10)

# Create an Event flag so the background thread knows when to stop on window close (Tworzymy flagę Event, aby wątek w tle wiedział, kiedy zakończyć pracę przy zamknięciu okna)
stop_event = threading.Event()


# Define the background function that captures and processes audio continuously (Definiujemy funkcję w tle, która ciągle przechwytuje i przetwarza dźwięk)
def audio_worker(speaker_name):
    # Design a 4th-order high-pass Butterworth filter above 20 Hz using SciPy (Projektujemy filtr górnoprzepustowy Butterwortha 4. rzędu powyżej 20 Hz za pomocą SciPy)
    sos_filter = signal.butter(N=4, Wn=20, btype="highpass", fs=SAMPLE_RATE, output="sos")

    # Get the loopback device linked to the chosen speaker (Pobieramy urządzenie loopback powiązane z wybranym głośnikiem)
    loopback_mic = sc.get_microphone(id=str(speaker_name), include_loopback=True)

    # Track the held peak value and decay speed (Śledzimy utrzymywany poziom szczytowy i szybkość jego opadania)
    peak_db = MIN_DB

    # Open the audio recording stream inside a context manager (Otwieramy strumień nagrywania audio wewnątrz menedżera kontekstu)
    with loopback_mic.recorder(samplerate=SAMPLE_RATE) as mic:
        # Keep running until stop_event is set when user closes the window (Działamy, dopóki stop_event nie zostanie ustawione przy zamykaniu okna)
        while not stop_event.is_set():
            # Capture one chunk of stereo audio samples (Przechwytujemy jedną paczkę próbek dźwięku stereo)
            chunk = mic.record(numframes=CHUNK_SIZE)

            # Mix stereo channels down to mono by averaging across axis 1 (Mieszamy kanały stereo do mono, uśredniając wzdłuż osi 1)
            mono = np.mean(chunk, axis=1)

            # Apply the SciPy filter to remove sub-audible low-frequency rumble (Nakładamy filtr SciPy, aby usunąć niesłyszalny niski dudniący szum)
            filtered = signal.sosfilt(sos_filter, mono)

            # Compute Root Mean Square (RMS) loudness of the chunk (Liczymy głośność skuteczną RMS dla paczki próbek)
            rms = np.sqrt(np.mean(np.square(filtered)))

            # Guard against log10(0) when audio is silent (Zabezpieczamy się przed log10(0), gdy panuje cisza)
            rms_safe = max(rms, 1e-10)

            # Convert linear RMS to decibels relative to full scale (Przeliczamy liniowy RMS na decybele względem pełnej skali)
            db = float(20.0 * np.log10(rms_safe))

            # Clamp current dB into the [-60.0, 0.0] display range (Przycinamy obecne dB do zakresu wyświetlania [-60.0, 0.0])
            db_clamped = float(np.clip(db, MIN_DB, MAX_DB))

            # Update peak hold: jump up immediately on louder sound, otherwise fall slowly (Aktualizujemy szczyt: skacze od razu przy głośniejszym dźwięku, a potem powoli opada)
            if db_clamped >= peak_db:
                # Set new peak to the louder current reading (Ustawiamy nowy szczyt na głośniejszy bieżący odczyt)
                peak_db = db_clamped
            else:
                # Slowly decay peak downward by 0.35 dB per chunk (Powoli obniżamy szczyt o 0.35 dB na paczkę próbek)
                peak_db = max(MIN_DB, peak_db - 0.35)

            # Try to push the new (db, peak) pair into the queue without blocking (Próbujemy wrzucić nową parę (db, peak) do kolejki bez blokowania)
            try:
                # Put the tuple into the queue (Wrzucamy krotkę do kolejki)
                level_queue.put_nowait((db_clamped, peak_db))
            # If the queue is temporarily full, drop the oldest item so we always stay real-time (Jeśli kolejka jest chwilowo pełna, wyrzucamy najstarszy element, żeby zachować czas rzeczywisty)
            except queue.Full:
                # Remove one old item from the queue (Usuwamy jeden stary element z kolejki)
                try:
                    level_queue.get_nowait()
                # Ignore empty race condition if another thread just read it (Ignorujemy sytuację pustej kolejki, jeśli inny wątek właśnie ją opróżnił)
                except queue.Empty:
                    pass
                # Insert the fresh reading now that space is free (Wstawiamy świeży odczyt, skoro zwolniło się miejsce)
                try:
                    level_queue.put_nowait((db_clamped, peak_db))
                # Ignore if still full (Ignorujemy, jeśli nadal pełna)
                except queue.Full:
                    pass