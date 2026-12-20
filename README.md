<div align="center">

# Wykres funkcji arcus cosinus

**Interaktywny program w Pythonie, który liczy `arccos(x)`, przyjmuje punkty od użytkownika, zapisuje je do CSV i eksportuje gotowy wykres z tabelą do PDF.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-ff7a3d)](https://docs.python.org/3/library/tkinter.html)
[![Matplotlib](https://img.shields.io/badge/wykresy-Matplotlib-4da3ff)](https://matplotlib.org/)
[![NumPy](https://img.shields.io/badge/matematyka-NumPy-59d499)](https://numpy.org/)
[![Devlog](https://img.shields.io/badge/devlog-29%20stron-ff7a3d)](docs/assets/Devlog_Arccos.pdf)

[Strona projektu (GitHub Pages)](https://ghoster-test.github.io/Projekt-na-programowanie/) · [Devlog PDF](docs/assets/Devlog_Arccos.pdf) · [Kod źródłowy](index.py)

<img src="docs/assets/app_main.png" alt="Okno aplikacji: tabela punktów po lewej, wykres arccos z pomarańczowymi punktami po prawej" width="820">

</div>

## Co potrafi program?

- **Interaktywny wykres arccos(x)** — krzywa wzorcowa z 1000 punktów, pomarańczowe punkty użytkownika z etykietami i prawa oś w stopniach.
- **Dwa sposoby dodawania punktów** — wpisz `x` w polu (z przecinkiem lub kropką) i naciśnij Enter albo kliknij w wykres.
- **Walidacja z czytelnymi komunikatami** — wartość spoza `[-1, 1]`, litera zamiast liczby czy puste pole kończą się oknem „Błąd” z podpowiedzią.
- **CSV przyjazny Excelowi** — zapis `utf-8-sig`, odczyt z przecinkiem, średnikiem lub tabulatorem, automatyczne wykrywanie nagłówka i przecinka dziesiętnego.
- **Eksport PDF w dwa kliknięcia** — strona 1: wykres z punktami, strona 2: tabela `Nr / x / arccos [rad] / arccos [°]`.
- **Tabela i status na żywo** — punkty posortowane po x, kolumny radiany i stopnie, status każdej akcji.

## Matematyka w 30 sekund

`arccos` to funkcja odwrotna do cosinusa: dla `x ∈ [-1, 1]` zwraca taki kąt `y ∈ [0, π]`, że `cos(y) = x`.

```text
y = arccos(x)   ⟺   cos(y) = x   i   y ∈ [0, π]
```

Wykres zaczyna się w `(-1, π)`, przechodzi przez `(0, π/2)` i kończy w `(1, 0)` — jest malejący na całej dziedzinie. Program liczy w radianach (`math.acos`, `np.arccos`), a stopnie pokazuje dodatkowo w tabeli i w PDF.

## Zrzuty ekranu

| Stan końcowy | Walidacja |
| --- | --- |
| ![Wykres z siedmioma punktami](docs/assets/app_main.png) | ![Okno błędu dla x = 2](docs/assets/app_error.png) |
| **Start programu** | **Punkt 0,5 z klawiatury** |
| ![Pusty program z krzywą wzorcową](docs/assets/app_clean.png) | ![Dodany punkt 0,5](docs/assets/app_typed.png) |

## Szybki start

```powershell
pip install matplotlib numpy
python index.py
```

Wymagania: **Python 3.10+** z tkinterem (na Windows jest w standardowej instalacji). Program działa na Windows, macOS i Linux.

Po uruchomieniu obok skryptu powstają pliki:

| Plik | Rola |
| --- | --- |
| `index.py` | cały program: 649 linii, 6 klas, 26 metod |
| `punkty_arccos.csv` | punkty użytkownika, zapisywane po każdej zmianie |
| `wykres_arccos.pdf` | wykres + tabela wygenerowane przyciskiem „Pobierz PDF” |

## Jak to jest zbudowane?

```text
PointData ──► FunctionPlot        dane, CSV, wykres
TrigonometricFunction ──► ArcCosFunction   matematyka (np.arccos)
Application                       okno Tkintera, tabela, przyciski, PDF
DataError                         czytelne komunikaty błędów
```

- `FunctionPlot` dziedziczy po `PointData` — ma gotowy zapis i odczyt CSV.
- `ArcCosFunction` dziedziczy po `TrigonometricFunction` i podmienia tylko wzór w `calculate()`.
- `Application` łączy jedno i drugie z interfejsem Tkintera i płótnem matplotlib.

## Devlog

Cały proces powstawania programu — od matematyki, przez architekturę, po każdą ważniejszą linię kodu — opisuje **29-stronicowy devlog PDF**:

**[📄 Pobierz Devlog_Arccos.pdf](docs/assets/Devlog_Arccos.pdf)**

---

<div align="center">
<sub>Projekt na programowanie · Zadanie 9 · Python · Tkinter · Matplotlib · NumPy · 2026</sub>
</div>
