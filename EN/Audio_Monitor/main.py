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


# Helper function that maps a dB value to an X pixel coordinate on the canvas (Funkcja pomocnicza mapująca wartość dB na współrzędną X w pikselach na płótnie)
def db_to_x(db_val, left_x, right_x):
    # Normalize dB from [MIN_DB, MAX_DB] to [0.0, 1.0] (Normalizujemy dB z zakresu [MIN_DB, MAX_DB] do przedziału [0.0, 1.0])
    ratio = (db_val - MIN_DB) / (MAX_DB - MIN_DB)
    # Clamp ratio between 0.0 and 1.0 (Ograniczamy proporcję do przedziału od 0.0 do 1.0)
    ratio = max(0.0, min(1.0, ratio))
    # Convert normalized ratio into pixel X position (Przeliczamy znormalizowaną proporcję na pozycję X w pikselach)
    return left_x + ratio * (right_x - left_x)


# Main GUI class that builds the window and animates the volume meter (Główna klasa GUI, która buduje okno i animuje miernik głośności)
class VolumeMonitorApp:
    # Initialize the application window and widgets (Inicjalizujemy okno aplikacji i widżety)
    def __init__(self, root, speaker_name):
        # Store reference to the main tkinter root window (Zapisujemy referencję do głównego okna tkinter)
        self.root = root
        # Set the window title bar text (Ustawiamy tekst na pasku tytułu okna)
        self.root.title("Live System Audio Volume Monitor")
        # Set fixed window size and dark background (Ustalamy stały rozmiar okna i ciemne tło)
        self.root.geometry("680x260")
        # Set dark charcoal background color on the window (Ustawiamy ciemnoszary kolor tła w oknie)
        self.root.configure(bg="#14171d")
        # Keep the window always on top so you can watch app volume in the background (Utrzymujemy okno zawsze na wierzchu, aby obserwować głośność aplikacji w tle)
        self.root.attributes("-topmost", True)

        # Store latest displayed dB values for smooth UI updates (Przechowujemy najnowsze wyświetlane wartości dB dla płynnych aktualizacji UI)
        self.current_db = MIN_DB
        self.peak_db = MIN_DB

        # Create top header label showing monitored speaker and status (Tworzymy górną etykietę nagłówka pokazującą monitorowany głośnik i status)
        self.header_label = tk.Label(
            root,
            text=f"Output: {speaker_name}",
            font=("Segoe UI", 10, "bold"),
            fg="#9aa5b1",
            bg="#14171d",
            anchor="w",
        )
        # Pack header label near top-left with padding (Układamy etykietę nagłówka blisko lewego górnego rogu z odstępami)
        self.header_label.pack(fill="x", padx=20, pady=(14, 2))

        # Create digital readout label for dBFS and loudness state (Tworzymy cyfrową etykietę pokazującą dBFS i stan głośności)
        self.readout_label = tk.Label(
            root,
            text="-60.0 dBFS  |  SILENT / QUIET",
            font=("Consolas", 16, "bold"),
            fg="#2ecc71",
            bg="#14171d",
            anchor="w",
        )
        # Pack readout label below header (Układamy etykietę odczytu pod nagłówkiem)
        self.readout_label.pack(fill="x", padx=20, pady=(0, 8))

        # Create the drawing canvas for the meter bar, scale ticks, and peak line (Tworzymy płótno rysunkowe dla paska miernika, podziałki i linii szczytu)
        self.canvas = tk.Canvas(
            root,
            width=640,
            height=135,
            bg="#1c212b",
            highlightthickness=1,
            highlightbackground="#2d3545",
        )
        # Pack the canvas into the window (Układamy płótno w oknie)
        self.canvas.pack(padx=20, pady=(0, 14))

        # Bind window close button (X) to our clean shutdown handler (Podpinamy przycisk zamknięcia okna (X) pod naszą funkcję czystego zamykania)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # Start the background audio capture thread as a daemon (Uruchamiamy wątek przechwytywania dźwięku w tle jako wątek demona)
        self.audio_thread = threading.Thread(
            target=audio_worker,
            args=(speaker_name,),
            daemon=True,
        )
        # Start executing the background thread (Rozpoczynamy działanie wątku w tle)
        self.audio_thread.start()

        # Draw initial meter frame and schedule periodic UI updates (Rysujemy początkowy stan miernika i planujemy cykliczne odświeżanie UI)
        self.update_ui()

    # Draw the meter bar, color zones, tick marks, and peak indicator (Rysujemy pasek miernika, strefy kolorów, kreski podziałki i wskaźnik szczytu)
    def draw_meter(self, current_db, peak_db):
        # Clear previous frame drawings from the canvas (Czyścimy poprzednie rysunki z płótna)
        self.canvas.delete("all")

        # Define horizontal margins for the volume bar inside the 640px canvas (Ustalamy poziome marginesy dla paska głośności wewnątrz płótna 640 px)
        left_x = 30
        right_x = 610

        # Define vertical position and height of the main volume bar (Ustalamy pionową pozycję i wysokość głównego paska głośności)
        bar_top = 34
        bar_bottom = 74

        # Draw dark track background behind the active bar (Rysujemy ciemne tło toru pod aktywnym paskiem)
        self.canvas.create_rectangle(
            left_x,
            bar_top,
            right_x,
            bar_bottom,
            fill="#101318",
            outline="#384152",
        )

        # Compute pixel boundaries for the three color zones: green, yellow, red (Liczymy granice w pikselach dla trzech stref kolorów: zielonej, żółtej, czerwonej)
        yellow_x = db_to_x(YELLOW_DB, left_x, right_x)
        red_x = db_to_x(RED_DB, left_x, right_x)
        current_x = db_to_x(current_db, left_x, right_x)

        # Draw green segment if current level is above MIN_DB (Rysujemy zielony segment, jeśli obecny poziom jest powyżej MIN_DB)
        if current_x > left_x:
            # Green ends at either current_x or yellow_x, whichever is smaller (Zieleń kończy się na current_x lub yellow_x - w zależności od tego, co jest mniejsze)
            green_end = min(current_x, yellow_x)
            self.canvas.create_rectangle(
                left_x,
                bar_top,
                green_end,
                bar_bottom,
                fill="#2ecc71",
                outline="",
            )

        # Draw yellow segment when level enters the [-18 dB, -6 dB] caution zone (Rysujemy żółty segment, gdy poziom wejdzie w strefę ostrzegawczą [-18 dB, -6 dB])
        if current_x > yellow_x:
            # Yellow ends at either current_x or red_x, whichever is smaller (Żółty kończy się na current_x lub red_x - w zależności od tego, co jest mniejsze)
            yellow_end = min(current_x, red_x)
            self.canvas.create_rectangle(
                yellow_x,
                bar_top,
                yellow_end,
                bar_bottom,
                fill="#f1c40f",
                outline="",
            )

        # Draw red segment when level exceeds -6 dB ("too loud" / near clipping) (Rysujemy czerwony segment, gdy poziom przekroczy -6 dB ("za głośno" / blisko przesteru))
        if current_x > red_x:
            self.canvas.create_rectangle(
                red_x,
                bar_top,
                current_x,
                bar_bottom,
                fill="#e74c3c",
                outline="",
            )

        # Draw vertical threshold markers on the bar for -18 dB and -6 dB (Rysujemy pionowe znaczniki progów na pasku dla -18 dB i -6 dB)
        for thresh_x, col in [(yellow_x, "#f1c40f"), (red_x, "#e74c3c")]:
            self.canvas.create_line(
                thresh_x,
                bar_top - 4,
                thresh_x,
                bar_bottom + 4,
                fill=col,
                width=2,
            )

        # Draw peak-hold vertical indicator line (Rysujemy pionową linię wskaźnika utrzymywanego szczytu)
        peak_x = db_to_x(peak_db, left_x, right_x)
        self.canvas.create_line(
            peak_x,
            bar_top - 6,
            peak_x,
            bar_bottom + 6,
            fill="#ffffff",
            width=2,
        )

        # List decibel tick values to display along the ruler below the bar (Lista wartości decybeli do wyświetlenia wzdłuż podziałki pod paskiem)
        ticks = [-60, -48, -36, -24, -18, -12, -6, 0]

        # Draw each tick mark and its dB label (Rysujemy każdą kreskę podziałki i jej opis w dB)
        for tick_db in ticks:
            # Convert tick dB value into X pixel coordinate (Przeliczamy wartość dB podziałki na współrzędną X w pikselach)
            tx = db_to_x(float(tick_db), left_x, right_x)
            # Draw short tick line just below the bar (Rysujemy krótką kreskę podziałki tuż pod paskiem)
            self.canvas.create_line(
                tx,
                bar_bottom + 6,
                tx,
                bar_bottom + 14,
                fill="#9aa5b1",
                width=1,
            )
            # Draw text label underneath the tick mark (Rysujemy etykietę tekstową pod kreską podziałki)
            self.canvas.create_text(
                tx,
                bar_bottom + 26,
                text=f"{tick_db}",
                fill="#cbd5e1",
                font=("Consolas", 9),
            )

        # Draw scale unit label on the bottom-right corner (Rysujemy podpis jednostki skali w prawym dolnym rogu)
        self.canvas.create_text(
            right_x,
            bar_bottom + 44,
            text="dBFS (Peak shown as white line)",
            fill="#7b8794",
            font=("Segoe UI", 8),
            anchor="e",
        )

    # Drain latest samples from the queue, update labels and canvas, and schedule next tick (Opróżniamy najnowsze próbki z kolejki, aktualizujemy etykiety i płótno oraz planujemy kolejny krok)
    def update_ui(self):
        # Read all currently queued items so we always display the freshest reading (Czytamy wszystkie aktualnie oczekujące elementy z kolejki, aby zawsze pokazywać najświeższy odczyt)
        latest = None
        while True:
            try:
                latest = level_queue.get_nowait()
            except queue.Empty:
                break

        # If a new reading arrived, update our stored dB values (Jeśli dotarł nowy odczyt, aktualizujemy zapisane wartości dB)
        if latest is not None:
            self.current_db, self.peak_db = latest

        # Choose status text and color based on current loudness thresholds (Dobieramy tekst statusu i kolor na podstawie progów głośności)
        if self.current_db >= RED_DB:
            status_text = "TOO LOUD!"
            status_color = "#e74c3c"
        elif self.current_db >= YELLOW_DB:
            status_text = "LOUD"
            status_color = "#f1c40f"
        else:
            status_text = "NORMAL"
            status_color = "#2ecc71"

        # Update the digital dBFS + status readout label (Aktualizujemy cyfrową etykietę dBFS + status)
        self.readout_label.config(
            text=f"{self.current_db:5.1f} dBFS  |  {status_text}",
            fg=status_color,
        )

        # Redraw the meter canvas with current and peak levels (Przerysowujemy płótno miernika z obecnym i szczytowym poziomem)
        self.draw_meter(self.current_db, self.peak_db)

        # Schedule update_ui to run again in 20 ms (~50 FPS) if stop_event is not set (Planujemy ponowne uruchomienie update_ui za 20 ms (~50 FPS), jeśli stop_event nie jest ustawione)
        if not stop_event.is_set():
            self.root.after(20, self.update_ui)

    # Handle window closing cleanly so background thread stops and window exits (Obsługujemy czyste zamykanie okna, aby wątek w tle się zatrzymał, a okno zamknęło)
    def on_close(self):
        # Signal the background thread to exit its loop (Sygnalizujemy wątkowi w tle, aby wyszedł ze swojej pętli)
        stop_event.set()
        # Destroy the tkinter window (Zamykamy i niszczymy okno tkinter)
        self.root.destroy()


# Standard Python entry point guard (Standardowy strażnik punktu wejścia programu w Pythonie)
if __name__ == "__main__":
    # Detect the default speaker output on Windows (Wykrywamy domyślne wyjście głośnikowe w Windows)
    speaker = sc.default_speaker()
    # Create the main application window (Tworzymy główne okno aplikacji)
    root = tk.Tk()
    # Instantiate the VolumeMonitorApp class (Tworzymy obiekt klasy VolumeMonitorApp)
    app = VolumeMonitorApp(root, speaker.name)
    # Enter the tkinter main event loop until the window is closed (Wchodzimy w główną pętlę zdarzeń tkinter aż do zamknięcia okna)
    root.mainloop()