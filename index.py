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
    """Klasa obsługująca menu i działanie całego programu."""

    def __init__(self):
        # Jeden obiekt aplikacji przechowuje obiekt wykresu i danych.
        self.plot = FunctionPlot()

    def run(self) -> None:
        """Wyświetla menu i wykonuje wybraną przez użytkownika czynność."""

        print("= Wykres funkcji arcus cosinus =")
        print("1. Wygeneruj punkty i zapisz do CSV")
        print("2. Odczytaj dane i wygeneruj wykres PDF")

        # input pobiera wybór użytkownika z klawiatury jako tekst.
        # strip usuwa możliwe spacje na początku i końcu wpisanej wartości.
        choice = input("Wybierz opcję (1 lub 2): ").strip()

        try:
            if choice == "1":
                # Wygenerowanie listy współrzędnych i zapis do pliku CSV.
                points = self.plot.generate_points()
                self.plot.save_points(points)
                print(f"Wygenerowano {len(points)} punktów.")
                print(f"Zapisano dane do: {self.plot.filename}")

            elif choice == "2":
                # Wyświetlenie opisów funkcji i utworzenie wykresu PDF.
                print(self.plot.function.description())
                self.plot.plot_saved_points()

            else:
                print("Błąd: wybierz 1 albo 2.")

        # Przechwycenie własnego wyjątku DataError i pokazanie czytelnego komunikatu.
        except DataError as error:
            print(f"Błąd: {error}")


# Warunek wykonuje poniższy kod tylko przy bezpośrednim uruchomieniu pliku.
# Nie uruchamia menu automatycznie, gdy plik zostanie zaimportowany przez inny moduł.
if __name__ == "__main__":
    Application().run()
