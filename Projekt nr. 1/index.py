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

# Tryb "Agg" pozwala tworzyć wykresy bez otwierania osobnego okna graficznego.
# Jest przydatny w środowisku szkolnym i podczas uruchamiania programu z terminala.
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# numpy pozwala wygodnie tworzyć tablice liczb i wykonywać obliczenia matematyczne.
import numpy as np

import os
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk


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

    def __init__(self, filename: str = "punkty_arccos.csv"):
        # Nazwa pliku domyślnie jest zamieniana na obiekt klasy Path.
        # Dzięki temu lepiej działają sprawdzanie istnienia pliku i operacje otwarcia.
        self.filename = Path(filename)

    def save_points(self, points: list[tuple[float, float]]) -> None:
        """Zapisuje listę punktów do pliku CSV."""

        try:
            # "w" oznacza zapis - istniejąca zawartość pliku zostanie zastąpiona.
            # newline="" zapobiega dodatkowym pustym wierszom w niektórych systemach.
            # encoding="utf-8" pozwala poprawnie zapisują polskie znaki i symbole.
            with self.filename.open("w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)

                # Pierwszy wiersz to nagłówek opisujący zawartość kolumn.
                writer.writerow(["x", "y"])

                # Rozpakowanie każdej pary (x, y) zapisanej na liście punktów.
                for x, y in points:
                    # Nie zapisujemy liczby NaN ani nieskończoności.
                    if not math.isfinite(x) or not math.isfinite(y):
                        raise DataError("Nie można zapisać punktu o wartości nieskończonej.")

                    # format(..., ".12g") ogranicza liczbę znaków do 12 cyfr
                    # i ułatwia późniejsze odczytanie danych.
                    writer.writerow([format(x, ".12g"), format(y, ".12g")])

        # OSError obsługuje problemy systemowe, np. brak uprawnień do zapisu.
        except OSError as error:
            raise DataError(f"Nie udało się zapisać pliku: {error}") from error

    def load_points(self) -> tuple[list[float], list[float]]:
        """Odczytuje i sprawdza wszystkie punkty zapisane w pliku CSV."""

        # Zapobieganie odczytaniu pliku, którego nie ma na dysku.
        if not self.filename.exists():
            raise DataError(f"Brak pliku: {self.filename}")

        # Oddzielne listy są używane, ponieważ wykres oczekuje osobnych wartości x i y.
        x_values: list[float] = []
        y_values: list[float] = []

        try:
            # "r" oznacza tryb odczytu pliku.
            with self.filename.open("r", newline="", encoding="utf-8") as file:
                reader = csv.reader(file)

                try:
                    # Pobieramy pierwszy wiersz jako nagłówek.
                    header = next(reader)
                except StopIteration as error:
                    raise DataError("Plik jest pusty.") from error

                # strip usuwa zbędne spacje, lower zamienia litery na małe.
                # Dzięki temu nagłówek x,y jest wymagany, ale wielkość liter nie ma znaczenia.
                if [text.strip().lower() for text in header] != ["x", "y"]:
                    raise DataError("Nieprawidłowy nagłówek. Oczekiwano: x,y")

                # enumerate zaczyna numerowanie od 2, ponieważ pierwszy wiersz to nagłówek.
                for number, row in enumerate(reader, start=2):
                    # Każdy wiersz danych musi mieć dokładnie dwie kolumny.
                    if len(row) != 2:
                        raise DataError(f"Wiersz {number}: oczekiwane są dwie wartości.")

                    try:
                        # Zamiana tekstu odczytanego z pliku na liczby zmiennoprzecinkowe.
                        x = float(row[0].strip())
                        y = float(row[1].strip())
                    except ValueError as error:
                        raise DataError(f"Wiersz {number}: dane nie są liczbami.") from error

                    # Sprawdzenie, czy liczby nie są NaN lub nieskończonością.
                    if not math.isfinite(x) or not math.isfinite(y):
                        raise DataError(f"Wiersz {number}: niedozwolona wartość.")

                    # Dodanie poprawnie zweryfikowanych wartości do list.
                    x_values.append(x)
                    y_values.append(y)

        except OSError as error:
            raise DataError(f"Nie udało się odczytać pliku: {error}") from error

        # Plik może zawierać nagłówek, ale nie mieć żadnych punktów danych.
        if not x_values:
            raise DataError("Plik nie zawiera żadnych punktów.")

        # Zwrócenie dwóch list gotowych do narysowania wykresu.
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

    def __init__(self, filename: str = "punkty_arccos.csv"):
        # super().__init__ uruchamia konstruktor klasy bazowej PointData.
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
    """Klasa obsługująca pełny interfejs graficzny programu."""

    def __init__(self):
        self.plot = FunctionPlot()

        self.root = tk.Tk()
        self.root.title("Wykres funkcji arcus cosinus")
        self.root.geometry("650x620")
        self.root.resizable(True, True)

        title = tk.Label(
            self.root,
            text="Wykres funkcji arcus cosinus",
            font=("Segoe UI", 16, "bold")
        )
        title.pack(pady=(12, 4))

        description = tk.Label(
            self.root,
            text="Dziedzina: x ∈ [-1, 1]  •  Wynik: y ∈ [0, π]  •  Jednostka: radiany",
            font=("Segoe UI", 10)
        )
        description.pack(pady=(0, 10))

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=12, pady=5)

        generated_tab = ttk.Frame(notebook, padding=15)
        custom_tab = ttk.Frame(notebook, padding=15)
        notebook.add(generated_tab, text="Generowanie punktów")
        notebook.add(custom_tab, text="Własne punkty")

        tk.Label(generated_tab, text="Liczba punktów:").grid(row=0, column=0, sticky="w")
        self.point_count = tk.Entry(generated_tab, width=15)
        self.point_count.insert(0, "401")
        self.point_count.grid(row=0, column=1, padx=8, pady=5, sticky="w")

        tk.Label(
            generated_tab,
            text="Minimum 2 punkty. Punkty zostaną rozmieszczone równo od -1 do 1.",
            foreground="#555555"
        ).grid(row=1, column=0, columnspan=3, sticky="w", pady=(3, 12))

        tk.Button(
            generated_tab,
            text="Wygeneruj i zapisz punkty",
            command=self.generate_generated_points
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=5)

        tk.Label(custom_tab, text="Wartości x:").grid(row=0, column=0, sticky="nw")
        self.custom_x = tk.Text(custom_tab, width=45, height=5)
        self.custom_x.grid(row=1, column=0, sticky="we", pady=5)
        self.custom_x.insert("1.0", "-1, -0.5, 0, 0.5, 1")

        custom_hint = tk.Label(
            custom_tab,
            text="Wpisuj liczby oddzielone przecinkami lub spacjami. Dozwolone: od -1 do 1.",
            foreground="#555555",
            justify="left"
        )
        custom_hint.grid(row=2, column=0, sticky="w", pady=(3, 5))

        self.custom_status = tk.Label(custom_tab, text="Wprowadź wartości x.", foreground="#555555")
        self.custom_status.grid(row=3, column=0, sticky="w", pady=(0, 5))

        tk.Button(
            custom_tab,
            text="Zapisz własne punkty",
            command=self.generate_custom_points
        ).grid(row=4, column=0, sticky="w", pady=5)

        self.custom_x.bind("<<Modified>>", self.validate_custom_values)

        action_frame = tk.Frame(self.root)
        action_frame.pack(pady=8)

        tk.Button(
            action_frame,
            text="Wygeneruj PDF i otwórz",
            command=self.generate_and_open_pdf,
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=6
        ).pack(side="left", padx=5)

        tk.Button(
            action_frame,
            text="Wyczyść komunikaty",
            command=self.clear_log,
            padx=12,
            pady=6
        ).pack(side="left", padx=5)

        self.status_text = tk.Text(self.root, height=8, width=75)
        self.status_text.pack(fill="both", expand=False, padx=12, pady=(5, 12))

        self.log("Gotowe. Wygeneruj punkty lub wprowadź własne wartości x.")
        self.root.mainloop()

    def log(self, message: str) -> None:
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END)

    def clear_log(self) -> None:
        self.status_text.delete("1.0", tk.END)

    def validate_custom_values(self, event=None) -> bool:
        """Sprawdza wartości własne na bieżąco i podpowiada poprawny format."""
        widget = self.custom_x
        widget.edit_modified(False)

        text = widget.get("1.0", tk.END).strip()
        if not text:
            self.custom_status.config(text="Podpowiedź: wpisz np. -1, -0.5, 0, 0.5, 1", foreground="#555555")
            return False

        normalized = text.replace(",", " ").replace(";", " ")
        parts = normalized.split()
        valid = True
        parsed = []

        for part in parts:
            try:
                value = float(part.replace(",", "."))
            except ValueError:
                valid = False
                break

            if not math.isfinite(value) or value < -1.0 or value > 1.0:
                valid = False
                break
            parsed.append(value)

        if valid and parsed:
            self.custom_status.config(
                text=f"OK — {len(parsed)} poprawnych wartości. Przykładowa liczba punktów: {len(parsed)}.",
                foreground="#087830"
            )
            return True

        self.custom_status.config(
            text="Błąd — używaj liczb z przedziału [-1, 1], np. -0.75 albo 0.25.",
            foreground="#c62828"
        )
        return False

    def parse_custom_values(self) -> list[float]:
        text = self.custom_x.get("1.0", tk.END).strip()
        if not text:
            raise DataError("Nie wpisano żadnej wartości x.")

        normalized = text.replace(",", " ").replace(";", " ")
        parts = normalized.split()

        try:
            values = [float(part.replace(",", ".")) for part in parts]
        except ValueError as error:
            raise DataError("Wartości x muszą być liczbami, np. -0.5, 0 lub 1.") from error

        for value in values:
            if not math.isfinite(value):
                raise DataError("Wartość x musi być liczbą skończoną.")
            if value < -1.0 or value > 1.0:
                raise DataError(f"Wartość x={value} jest poza dziedziną [-1, 1].")

        return values

    def generate_generated_points(self) -> None:
        self.clear_log()

        try:
            text = self.point_count.get().strip()
            number_of_points = int(text)
            points = self.plot.generate_points(number_of_points)
            self.plot.save_points(points)
            self.log(f"Wygenerowano i zapisano {len(points)} punktów do: {self.plot.filename}")
        except ValueError:
            messagebox.showerror("Błąd", "Liczba punktów musi być liczbą całkowitą.")
            self.log("Błąd: liczba punktów musi być liczbą całkowitą.")
        except DataError as error:
            messagebox.showerror("Błąd", str(error))
            self.log(f"Błąd: {error}")

    def generate_custom_points(self) -> None:
        self.clear_log()

        try:
            x_values = self.parse_custom_values()
            y_values = self.plot.function.calculate(np.array(x_values))
            points = [(float(x), float(y)) for x, y in zip(x_values, y_values)]
            self.plot.save_points(points)

            self.log(f"Zapisano {len(points)} własnych punktów do: {self.plot.filename}")
            for x, y in points:
                self.log(f"x = {x:.12g}, y = {y:.12g}")
        except DataError as error:
            messagebox.showerror("Błąd", str(error))
            self.log(f"Błąd: {error}")

    def generate_and_open_pdf(self) -> None:
        self.clear_log()

        try:
            if not self.plot.filename.exists():
                raise DataError("Najpierw wygeneruj punkty lub własne punkty.")

            output_pdf = Path("wykres_arccos.pdf").resolve()
            self.plot.plot_saved_points(str(output_pdf))

            if sys.platform == "win32":
                os.startfile(str(output_pdf))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(output_pdf)])
            else:
                subprocess.Popen(["xdg-open", str(output_pdf)])

            self.log(f"Wygenerowano i otwarto plik: {output_pdf}")
        except DataError as error:
            messagebox.showerror("Błąd", str(error))
            self.log(f"Błąd: {error}")
        except Exception as error:
            messagebox.showerror("Błąd", f"Nie udało się otworzyć PDF: {error}")
            self.log(f"Błąd: {error}")


# Warunek wykonuje poniższy kod tylko przy bezpośrednim uruchomieniu pliku.
# Nie uruchamia menu automatycznie, gdy plik zostanie zaimportowany przez inny moduł.
if __name__ == "__main__":
    Application()
