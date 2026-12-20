# ================================================================
# ZADANIE 9 - wykres funkcji arcus cosinus (arccos)
# ================================================================

# csv: moduł do zapisywania i odczytywania danych w formacie CSV.
import csv

# math: zawiera stałą π oraz funkcję sprawdzającą skończoność liczb.
import math

# pathlib: pozwala łatwo i bezpiecznie operować na nazwach i ścieżkach plików.
from pathlib import Path

# matplotlib służy do tworzenia wykresów i zapisywania ich do pliku PDF.
import matplotlib

# Tryb graficzny Tkinter — wykres zostaje osadzony bezpośrednio w oknie programu.
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

# numpy pozwala wygodnie tworzyć tablice liczb i wykonywać obliczenia matematyczne.
import numpy as np

import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class DataError(Exception):
    """
    Własny typ wyjątku.

    Służy do przekazywania czytelnych komunikatów o błędach pliku,
    błędnych danych lub problemach podczas zapisu wykresu.
    """


class PointData:
    """
    Klasa bazowa odpowiadająca za operacje na pliku z punktami.

    Przechowuje nazwę pliku oraz zawiera metody zapisujące i odczytujące
    pary współrzędnych (x, y).
    """

    def __init__(self, filename: str = None):
        # Plik jest domyślnie przechowywany obok programu, niezależnie od
        # katalogu, z którego uruchomiono skrypt.
        if filename is None:
            filename = str(Path(__file__).resolve().parent / "punkty_arccos.csv")
        self.filename = Path(filename)

    def save_points(self, points: list[tuple[float, float]]) -> None:
        """Zapisuje wyłącznie podane punkty użytkownika do pliku CSV."""

        try:
            unique_points: list[tuple[float, float]] = []
            seen: set[float] = set()
            for x, y in points:
                if not math.isfinite(x) or not math.isfinite(y):
                    raise DataError("Nie można zapisać punktu o wartości nieskończonej.")
                if x < -1.0 or x > 1.0:
                    raise DataError("Wartość x musi należeć do przedziału [-1, 1].")
                key = round(x, 12)
                if key not in seen:
                    seen.add(key)
                    unique_points.append((x, float(math.acos(x))))

            with self.filename.open("w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file, delimiter=",")
                writer.writerow(["x", "y"])
                for x, y in unique_points:
                    writer.writerow([format(x, ".12g"), format(y, ".12g")])

        except OSError as error:
            raise DataError(f"Nie udało się zapisać pliku: {error}") from error

    def load_points(self) -> tuple[list[float], list[float]]:
        """Odczytuje CSV z nagłówkiem x,y, innym układem kolumn lub plik bez nagłówka."""

        if not self.filename.exists():
            raise DataError(f"Brak pliku: {self.filename}")

        x_values: list[float] = []
        y_values: list[float] = []

        try:
            with self.filename.open("r", newline="", encoding="utf-8-sig") as file:
                sample = file.read(4096)
                file.seek(0)

                if not sample.strip():
                    raise DataError("Plik jest pusty.")

                try:
                    dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
                except csv.Error:
                    dialect = csv.excel

                reader = csv.reader(file, dialect)
                rows = list(reader)

            if not rows:
                raise DataError("Plik jest pusty.")

            first_normalized = [str(value).strip().lower().replace(" ", "") for value in rows[0]]
            has_header = bool(first_normalized) and first_normalized[0] in ("x", "argument", "wartoscx")
            data_rows = rows[1:] if has_header else rows

            seen: set[float] = set()
            for number, row in enumerate(data_rows, start=(2 if has_header else 1)):
                if not row or all(not str(value).strip() for value in row):
                    continue
                if len(row) < 1:
                    raise DataError(f"Wiersz {number}: brakuje wartości x.")

                try:
                    x = float(str(row[0]).strip().replace(" ", "").replace("\u00a0", "").replace(",", "."))
                except ValueError as error:
                    raise DataError(f"Wiersz {number}: wartość x nie jest liczbą.") from error

                if not math.isfinite(x):
                    raise DataError(f"Wiersz {number}: niedozwolona wartość.")
                if x < -1.0 or x > 1.0:
                    raise DataError(f"Wiersz {number}: wartość x musi należeć do przedziału [-1, 1].")

                y = float(math.acos(x))
                key = round(x, 12)
                if key not in seen:
                    seen.add(key)
                    x_values.append(x)
                    y_values.append(y)

        except OSError as error:
            raise DataError(f"Nie udało się odczytać pliku: {error}") from error

        if not x_values:
            raise DataError("Plik nie zawiera żadnych punktów.")

        return x_values, y_values


class TrigonometricFunction:
    """
    Klasa bazowa dla funkcji trygonometrycznych.

    Definiuje wspólny wygląd i wymagane metody dla klas pochodnych.
    To przykład dziedziczenia i polimorfizmu.
    """

    name = "Funkcja trygonometryczna"

    def calculate(self, x_values: np.ndarray) -> np.ndarray:
        """Wspólny interfejs obliczania wartości funkcji."""
        # Ta klasa nie zna konkretnego wzoru, dlatego zgłasza błąd,
        # jeśli ktoś spróbuje bezpośrednio użyć tej metody.
        raise NotImplementedError("Brak implementacji funkcji.")

    def description(self) -> str:
        # Domyślny opis klasy bazowej.
        return "Dziedzina i przeciwdziedzina zależą od konkretnej funkcji."


class ArcCosFunction(TrigonometricFunction):
    """
    Klasa pochodna implementująca konkretną funkcję arcus cosinus.

    Dziedziczy po klasie TrigonometricFunction i zastępuje jej metody.
    """

    name = "y = arccos(x)"

    def calculate(self, x_values: np.ndarray) -> np.ndarray:
        # np.arccos oblicza dla każdej wartości x wynik funkcji arccos w radianach.
        return np.arccos(x_values)

    def description(self) -> str:
        # Szczegółowy opis pojawiający się w menu po odczycie danych.
        return (
            "Funkcja odwrotna do cosinusa: y = arccos(x). "
            "Dziedzina: x ∈ [-1, 1], przeciwdziedzina: y ∈ [0, π]. "
            "Argumenty są mierzone w liczbach rzeczywistych, a wynik w radianach."
        )


class FunctionPlot(PointData):
    """
    Klasa pochodna odpowiedzialna za punkty i wykres.

    Dziedziczy po PointData, więc może korzystać z save_points i load_points.
    Przechowuje obiekt ArcCosFunction i wykorzystuje jego metodę calculate.
    """

    def __init__(self, filename: str = None):
        if filename is None:
            filename = str(Path(__file__).resolve().parent / "punkty_arccos.csv")
        super().__init__(filename)

        # Utworzenie obiektu funkcji matematycznej.
        self.function = ArcCosFunction()

    def generate_points(self, number_of_points: int = 401) -> list[tuple[float, float]]:
        """Generuje punkty funkcji arcus cosinus w jej dziedzinie."""

        # Wykres musi mieć co najmniej dwa punkty.
        if number_of_points < 2:
            raise DataError("Liczba punktów musi wynosić co najmniej 2.")

        # np.linspace tworzy równomiernie rozmieszczone liczby od -1 do 1.
        x_array = np.linspace(-1.0, 1.0, number_of_points)

        # Polimorfizm: calculate może być obsługiwane przez klasę pochodną ArcCosFunction.
        y_array = self.function.calculate(x_array)

        # zip łączy każdą wartość x z odpowiadającą jej wartością y.
        # float zamienia wartości numpy na zwykłe liczby Python.
        return [(float(x), float(y)) for x, y in zip(x_array, y_array)]

    def plot_saved_points(self, output_pdf: str = "wykres_arccos.pdf") -> None:
        """Odczytuje dane z CSV i zapisuje wykres do pliku PDF."""

        # Najpierw odczytujemy i sprawdzamy wszystkie punkty zapisane w pliku.
        x_values, y_values = self.load_points()

        # Tworzymy płótno wykresu o szerokości 9 i wysokości 6 cali.
        plt.figure(figsize=(9, 6))

        # Rysujemy punkty odczytane z pliku jako niebieską linię.
        plt.plot(x_values, y_values, color="blue", linewidth=2, label="Punkty z pliku")

        # Drugi zestaw 1000 punktów tworzy bardziej gładką krzywą wzorcową.
        x_exact = np.linspace(-1.0, 1.0, 1000)
        y_exact = self.function.calculate(x_exact)

        # czerwona przerywana linia przedstawia właściwą funkcję arccos.
        plt.plot(x_exact, y_exact, color="red", linestyle="--", linewidth=1.5,
                 label="Właściwa funkcja arccos")

        # Nazwy osi i tytuł wykresu.
        plt.title("Wykres funkcji arcus cosinus")
        plt.xlabel("x")
        plt.ylabel("y [rad]")

        # Ustawienie granic osi i dodanie siatki.
        plt.xlim(-1.05, 1.05)
        plt.ylim(-0.15, math.pi + 0.15)
        plt.grid(True, linestyle="--", alpha=0.7)

        # Dodanie pionowej i poziomej osi układu współrzędnych.
        plt.axhline(0, color="black", linewidth=0.6)
        plt.axvline(0, color="black", linewidth=0.6)

        # Legenda wyjaśnia znaczenie kolorów i linii.
        plt.legend()

        # Tekst do celującego elementu zadania: opis właściwości funkcji.
        info = (
            "y = arccos(x)\n"
            "Dziedzina: [-1, 1]\n"
            "Przeciwdziedzina: [0, π]\n"
            "Wynik podany w radianach"
        )

        # Umieszczenie informacji w lewym dolnym rogu wykresu.
        plt.text(0.02, 0.03, info, transform=plt.gca().transAxes,
                 fontsize=9, verticalalignment="bottom",
                 bbox={"boxstyle": "round", "facecolor": "white", "alpha": 0.85})

        try:
            # Dopasowanie marginesów przed zapisaniem pliku.
            plt.tight_layout()

            # Zapisanie wykresu bezpośrednio do dokumentu PDF.
            plt.savefig(output_pdf, format="pdf")
        except (OSError, ValueError) as error:
            raise DataError(f"Nie udało się zapisać wykresu PDF: {error}") from error
        finally:
            # Zamknięcie wykresu zwalnia pamięć i kończy bieżącą figurę.
            plt.close()

        print(f"Zapisano wykres do pliku: {output_pdf}")


class Application:
    """Interaktywny interfejs: lista punktów po lewej i wykres po prawej."""

    def __init__(self):
        self.plot = FunctionPlot()
        self.points: list[tuple[float, float]] = []

        self.root = tk.Tk()
        self.root.title("Wykres funkcji arcus cosinus")
        self.root.geometry("1100x620")
        self.root.minsize(850, 520)
        self.root.resizable(True, True)

        left = ttk.Frame(self.root, padding=10)
        left.pack(side="left", fill="y")

        ttk.Label(left, text="Dodawanie punktów", font=("Segoe UI", 11, "bold")).pack(anchor="w")

        entry_row = ttk.Frame(left)
        entry_row.pack(fill="x", pady=(5, 3))
        ttk.Label(entry_row, text="Wartość x:").pack(side="left")
        self.custom_x = ttk.Entry(entry_row, width=12)
        self.custom_x.pack(side="left", padx=(6, 6))
        self.custom_x.bind("<Return>", lambda event: self.add_manual_point())
        ttk.Button(entry_row, text="Dodaj punkt", command=self.add_manual_point).pack(side="left")

        ttk.Label(
            left,
            text="Kliknij wykres lub wpisz x z przedziału [-1, 1].",
            foreground="#555555",
            wraplength=300,
        ).pack(anchor="w", pady=(2, 7))

        columns = ("x", "y", "stopnie")
        self.table = ttk.Treeview(left, columns=columns, show="headings", height=16, selectmode="extended")
        self.table.heading("x", text="x")
        self.table.heading("y", text="arccos [rad]")
        self.table.heading("stopnie", text="[°]")
        self.table.column("x", width=80, anchor="e")
        self.table.column("y", width=100, anchor="e")
        self.table.column("stopnie", width=75, anchor="e")
        self.table.pack(fill="both", expand=True)
        self.table.bind("<Delete>", lambda event: self.delete_selected())

        buttons = ttk.Frame(left)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Usuń zaznaczony", command=self.delete_selected).pack(side="left")
        ttk.Button(buttons, text="Usuń wszystkie", command=self.clear_all).pack(side="left", padx=(6, 0))

        pdf_row = ttk.Frame(left)
        pdf_row.pack(fill="x", pady=(8, 0))
        ttk.Button(pdf_row, text="Pobierz PDF", command=self.export_pdf).pack(side="left")

        csv_row = ttk.Frame(left)
        csv_row.pack(fill="x", pady=(6, 0))
        ttk.Button(csv_row, text="Otwórz CSV", command=self.open_csv).pack(side="left")
        ttk.Button(csv_row, text="Zapisz CSV jako", command=self.save_csv_as).pack(side="left", padx=(6, 0))

        self.status = tk.StringVar(value="Gotowe. Kliknij wykres albo wpisz punkt.")
        ttk.Label(left, textvariable=self.status, foreground="#555555", wraplength=300, justify="left").pack(
            anchor="w", pady=(8, 0)
        )

        self.csv_label = tk.StringVar(value="CSV: " + str(self.plot.filename.resolve()))
        ttk.Label(left, textvariable=self.csv_label, foreground="#555555", wraplength=300, justify="left").pack(
            anchor="w", pady=(5, 0)
        )

        right = ttk.Frame(self.root, padding=(0, 10, 10, 10))
        right.pack(side="right", fill="both", expand=True)

        self.figure = Figure(figsize=(7.2, 5.8), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=right)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.canvas.mpl_connect("button_press_event", self.on_plot_click)

        self.load_saved_points()
        self.refresh()
        self.custom_x.focus_set()
        self.root.mainloop()

    def parse_x(self, text: str) -> float:
        text = text.strip().replace(",", ".")
        if not text:
            raise DataError("Wpisz liczbę, np. 0,5.")
        try:
            value = float(text)
        except ValueError as error:
            raise DataError("To nie jest liczba. Spróbuj np. 0,5.") from error
        if not math.isfinite(value):
            raise DataError("Wartość musi być liczbą skończoną.")
        if value < -1.0 or value > 1.0:
            raise DataError("Wartość x musi należeć do przedziału [-1, 1].")
        return value

    def add_manual_point(self) -> None:
        try:
            x = self.parse_x(self.custom_x.get())
            self.add_point(x)
            self.custom_x.delete(0, tk.END)
            self.custom_x.focus_set()
        except DataError as error:
            messagebox.showerror("Błąd", str(error))
            self.status.set(str(error))

    def on_plot_click(self, event) -> None:
        if event.inaxes is not self.ax or event.xdata is None:
            return
        x = round(float(event.xdata), 4)
        if -1.0 <= x <= 1.0:
            self.add_point(x)

    def add_point(self, x: float) -> None:
        y = float(math.acos(x))
        key = round(x, 12)
        if any(round(existing_x, 12) == key for existing_x, _ in self.points):
            self.status.set("Ten punkt już znajduje się na liście.")
            return
        self.points.append((x, y))
        self.save_points()
        self.refresh()
        self.status.set(
            "Dodano punkt: x={:.4g}, y={:.4f} rad".format(x, y)
        )

    def delete_selected(self) -> None:
        selected = self.table.selection()
        if not selected:
            self.status.set("Zaznacz jeden lub więcej punktów po lewej stronie.")
            return

        indexes = sorted((self.table.index(item) for item in selected), reverse=True)
        for index in indexes:
            del self.points[index]
        self.save_points()
        self.refresh()
        self.status.set("Usunięto zaznaczone punkty: {}".format(len(indexes)))

    def clear_all(self) -> None:
        if not self.points:
            self.status.set("Lista punktów jest już pusta.")
            return
        if not messagebox.askyesno("Potwierdzenie", "Usunąć wszystkie punkty z wykresu i CSV?"):
            return
        self.points = []
        self.save_points()
        self.refresh()
        self.status.set("Wyczyszczono wszystkie punkty.")

    def save_points(self) -> None:
        try:
            self.plot.save_points(self.points)
            self.csv_label.set("CSV: " + str(self.plot.filename.resolve()))
        except DataError as error:
            messagebox.showerror("Błąd zapisu CSV", str(error))
            self.status.set(str(error))

    def load_saved_points(self) -> None:
        try:
            if not self.plot.filename.exists():
                self.save_points()
                return
            x_values, y_values = self.plot.load_points()

            # Stare wersje programu mogły zapisać wygenerowaną krzywą jako
            # tysiące punktów. Nie traktujemy jej jako listy punktów użytkownika.
            if len(x_values) > 200:
                differences = [x_values[index + 1] - x_values[index]
                              for index in range(len(x_values) - 1)]
                if differences and max(difference for difference in differences) - min(difference for difference in differences) < 1e-3:
                    self.points = []
                    self.save_points()
                    self.status.set("Usunięto wygenerowaną listę setek punktów.")
                    return

            self.points = list(zip(x_values, y_values))
        except DataError:
            self.points = []

    def format_number(self, value: float) -> str:
        return "{:.4f}".format(value).rstrip("0").rstrip(".").replace(".", ",") or "0"

    def refresh(self) -> None:
        self.table.delete(*self.table.get_children())
        for x, y in sorted(self.points, key=lambda point: point[0]):
            degrees = math.degrees(y)
            self.table.insert("", "end", values=(self.format_number(x), "{:.4f}".format(y).replace(".", ","), "{:.2f}".format(degrees).replace(".", ",")))
        self.table.yview_moveto(1.0)
        self.draw_plot()

    def draw_plot(self) -> None:
        ax = self.ax
        ax.clear()

        ax.set_title("Wykres funkcji arcus cosinus")
        ax.set_xlabel("x")
        ax.set_ylabel("y [rad]")

        x_exact = np.linspace(-1.0, 1.0, 1000)
        y_exact = self.plot.function.calculate(x_exact)
        ax.plot(x_exact, y_exact, color="blue", linewidth=2, label="Punkty z pliku")
        ax.plot(x_exact, y_exact, color="red", linestyle="--", linewidth=1.5, label="Właściwa funkcja arccos")

        ax.set_xlim(-1.05, 1.05)
        ax.set_ylim(-0.15, math.pi + 0.15)
        ax.grid(True, linestyle="--", alpha=0.7)
        ax.axhline(0, color="black", linewidth=0.6)
        ax.axvline(0, color="black", linewidth=0.6)

        if self.points:
            px = np.array([point[0] for point in self.points])
            py = np.array([point[1] for point in self.points])
            ax.scatter(px, py, color="#eb6834", s=55, zorder=4, edgecolors="white", label="Dodane punkty")

            font_size = max(5.5, 9.0 - len(px) / 8.0)
            for index in np.argsort(px):
                x = float(px[index])
                y = float(py[index])
                rank = int(index)
                xytext = (6, 7) if rank % 2 == 0 else (-6, -12)
                align = "left" if rank % 2 == 0 else "right"
                ax.annotate(
                    "({}; {:.3f})".format(self.format_number(x), y),
                    (x, y),
                    textcoords="offset points",
                    xytext=xytext,
                    ha=align,
                    fontsize=font_size,
                    zorder=5,
                )

        info = (
            "y = arccos(x)\n"
            "Dziedzina: [-1, 1]\n"
            "Przeciwdziedzina: [0, π]\n"
            "Wynik podany w radianach"
        )
        ax.text(
            0.02, 0.03, info, transform=ax.transAxes, fontsize=9,
            verticalalignment="bottom", bbox={"boxstyle": "round", "facecolor": "white", "alpha": 0.85}
        )
        ax.legend()
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def export_pdf(self) -> None:
        initial_dir = str(self.plot.filename.resolve().parent)
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Zapisz wykres jako PDF",
            defaultextension=".pdf",
            filetypes=[("Pliki PDF", "*.pdf")],
            initialdir=initial_dir,
            initialfile="wykres_arccos.pdf",
        )
        if not path:
            return

        try:
            with PdfPages(path) as pdf:
                pdf.savefig(self.figure)

                table_fig = Figure(figsize=(8.27, 11.69), dpi=100)
                table_ax = table_fig.add_subplot(111)
                table_ax.axis("off")
                table_ax.set_title("Lista zaznaczonych punktów — arcus cosinus", fontsize=14, pad=20)

                rows = []
                for number, (x, y) in enumerate(sorted(self.points, key=lambda point: point[0]), start=1):
                    rows.append([
                        str(number),
                        self.format_number(x),
                        "{:.4f}".format(y).replace(".", ","),
                        "{:.2f}".format(math.degrees(y)).replace(".", ","),
                    ])

                table = table_ax.table(
                    cellText=rows,
                    colLabels=["Nr", "x", "arccos [rad]", "arccos [°]"],
                    loc="upper center",
                    cellLoc="center",
                )
                table.auto_set_font_size(False)
                table.set_fontsize(9)
                table.scale(1, 1.35)
                pdf.savefig(table_fig)

            resolved_path = str(Path(path).resolve())
            self.status.set("Zapisano PDF: " + resolved_path)
            if messagebox.askyesno("PDF zapisany", "PDF został zapisany:\n{}\n\nCzy otworzyć plik?".format(resolved_path)):
                self.open_file(resolved_path)
        except (OSError, ValueError) as error:
            messagebox.showerror("Błąd PDF", "Nie udało się zapisać PDF:\n{}".format(error))
            self.status.set("Błąd zapisu PDF: {}".format(error))

    def open_file(self, path: str) -> None:
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    def open_csv(self) -> None:
        initial_dir = str(self.plot.filename.resolve().parent)
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Otwórz plik CSV z punktami",
            filetypes=[("Pliki CSV", "*.csv"), ("Wszystkie pliki", "*")],
            initialdir=initial_dir,
        )
        if not path:
            return

        previous_filename = self.plot.filename
        selected_filename = Path(path).resolve()

        try:
            self.plot.filename = selected_filename
            x_values, y_values = self.plot.load_points()
            self.points = list(zip(x_values, y_values))
            self.refresh()
            self.csv_label.set("CSV: " + str(selected_filename))
            self.status.set("Otwarto i aktywne nadpisywanie: " + str(selected_filename))
        except DataError as error:
            self.plot.filename = previous_filename
            messagebox.showerror("Błąd pliku CSV", str(error))
            self.status.set(str(error))

    def save_csv_as(self) -> None:
        initial_dir = str(self.plot.filename.resolve().parent)
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Zapisz punkty do CSV",
            defaultextension=".csv",
            filetypes=[("Pliki CSV", "*.csv")],
            initialdir=initial_dir,
            initialfile=self.plot.filename.name,
        )
        if not path:
            return

        previous_filename = self.plot.filename
        selected_filename = Path(path).resolve()

        try:
            self.plot.filename = selected_filename
            self.plot.save_points(self.points)
            self.csv_label.set("CSV: " + str(selected_filename))
            self.status.set("Zapisano i aktywne nadpisywanie: " + str(selected_filename))
        except DataError as error:
            self.plot.filename = previous_filename
            messagebox.showerror("Błąd zapisu CSV", str(error))
            self.status.set(str(error))


# Warunek wykonuje poniższy kod tylko przy bezpośrednim uruchomieniu pliku.
# Nie uruchamia menu automatycznie, gdy plik zostanie zaimportowany przez inny moduł.
if __name__ == "__main__":
    Application()
