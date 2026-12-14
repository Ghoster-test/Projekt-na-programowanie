import csv
import math
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "punkty_arccos.csv")
CSV_DELIMITER = ","


class ArccosApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Arcus cosinus - własne punkty")
        self.root.geometry("1100x620")
        self.points = []

        self.build_ui()
        self.load_csv()
        self.refresh()

    def build_ui(self):
        left = ttk.Frame(self.root, padding=10)
        left.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(left, text="Wartość x z przedziału [-1, 1]:").pack(anchor="w")

        row = ttk.Frame(left)
        row.pack(fill=tk.X, pady=(4, 0))
        self.entry = ttk.Entry(row, width=14)
        self.entry.pack(side=tk.LEFT)
        self.entry.bind("<Return>", lambda e: self.add_from_entry())
        self.entry.focus_set()
        ttk.Button(row, text="Dodaj punkt", command=self.add_from_entry).pack(side=tk.LEFT, padx=6)

        self.status = tk.StringVar(value="Wpisz x (np. 0,5) i naciśnij Enter albo kliknij na wykresie.")
        ttk.Label(left, textvariable=self.status, wraplength=300, foreground="#555555").pack(
            anchor="w", pady=(6, 8)
        )

        columns = ("x", "rad", "deg")
        self.table = ttk.Treeview(left, columns=columns, show="headings", height=16, selectmode="extended")
        self.table.heading("x", text="x")
        self.table.heading("rad", text="arccos [rad]")
        self.table.heading("deg", text="arccos [°]")
        self.table.column("x", width=80, anchor="e")
        self.table.column("rad", width=100, anchor="e")
        self.table.column("deg", width=90, anchor="e")
        self.table.pack(fill=tk.BOTH, expand=True)
        self.table.bind("<Delete>", lambda e: self.delete_selected())

        buttons = ttk.Frame(left)
        buttons.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(buttons, text="Usuń zaznaczone", command=self.delete_selected).pack(side=tk.LEFT)
        ttk.Button(buttons, text="Wyczyść wszystko", command=self.clear_all).pack(side=tk.LEFT, padx=6)

        pdf_row = ttk.Frame(left)
        pdf_row.pack(fill=tk.X, pady=(6, 0))
        ttk.Button(pdf_row, text="Pobierz PDF", command=self.export_pdf).pack(side=tk.LEFT)

        csv_row = ttk.Frame(left)
        csv_row.pack(fill=tk.X, pady=(6, 0))
        ttk.Button(csv_row, text="Otwórz CSV", command=self.open_csv).pack(side=tk.LEFT)
        ttk.Button(csv_row, text="Zapisz CSV jako", command=self.save_csv_as).pack(side=tk.LEFT, padx=6)

        self.file_label = tk.StringVar(value="Plik CSV: " + CSV_FILE)
        ttk.Label(left, textvariable=self.file_label, wraplength=300, foreground="#555555").pack(
            anchor="w", pady=(10, 0)
        )

        right = ttk.Frame(self.root, padding=(0, 10, 10, 10))
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.figure = Figure(figsize=(6.5, 5), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=right)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.canvas.mpl_connect("button_press_event", self.on_plot_click)

    def parse_x(self, text):
        text = text.strip().replace(",", ".")
        if not text:
            raise ValueError("Wpisz liczbę, na przykład 0,5.")
        try:
            value = float(text)
        except ValueError:
            raise ValueError("To nie jest liczba. Spróbuj np. 0,5.")
        if not math.isfinite(value):
            raise ValueError("To nie jest poprawna liczba.")
        if value < -1 or value > 1:
            raise ValueError("arccos jest określony tylko dla x z przedziału [-1, 1].")
        return value

    def add_from_entry(self):
        try:
            x = self.parse_x(self.entry.get())
        except ValueError as error:
            self.status.set(str(error))
            return
        self.add_point(x)
        self.entry.delete(0, tk.END)
        self.entry.focus_set()

    def on_plot_click(self, event):
        if event.inaxes is not self.ax or event.xdata is None:
            return
        x = round(float(event.xdata), 4)
        if -1 <= x <= 1:
            self.add_point(x)

    def add_point(self, x):
        key = round(float(x), 12)
        if any(round(float(existing), 12) == key for existing in self.points):
            self.status.set("Ten punkt już znajduje się na liście.")
            return
        self.points.append(x)
        self.save_csv()
        self.refresh()
        self.status.set(
            "Dodano: arccos({}) = {:.4f} rad = {:.2f}°".format(
                self.fmt(x), math.acos(x), math.degrees(math.acos(x))
            )
        )

    def delete_selected(self):
        selected = self.table.selection()
        if not selected:
            self.status.set("Zaznacz punkty w tabeli, które chcesz usunąć.")
            return
        indexes = sorted((self.table.index(item) for item in selected), reverse=True)
        for index in indexes:
            del self.points[index]
        self.save_csv()
        self.refresh()
        self.status.set("Usunięto punkty: {}".format(len(indexes)))

    def clear_all(self):
        self.points = []
        self.save_csv()
        self.refresh()
        self.status.set("Wyczyszczono wszystkie punkty.")

    def fmt(self, value):
        return "{:.4f}".format(value).rstrip("0").rstrip(".").replace(".", ",") or "0"

    def refresh(self):
        self.table.delete(*self.table.get_children())
        for x in self.points:
            rad = math.acos(x)
            self.table.insert(
                "",
                tk.END,
                values=(self.fmt(x), "{:.4f}".format(rad), "{:.2f}".format(math.degrees(rad))),
            )
        self.table.yview_moveto(1.0)
        self.draw_plot()

    def draw_plot(self):
        ax = self.ax
        ax.clear()
        ax.axhline(0, color="#222222", linewidth=1.3, zorder=1.8)
        ax.axvline(0, color="#222222", linewidth=1.3, zorder=1.8)
        xs = np.linspace(-1, 1, 400)
        ax.plot(xs, np.arccos(xs), color="#2a78d6", linewidth=2, label="y = arccos x")

        if self.points:
            px = np.array(self.points)
            py = np.arccos(px)
            ax.scatter(px, py, color="#eb6834", s=55, zorder=3, edgecolors="white", label="twoje punkty")
            font_size = max(5.0, 9.0 - len(px) / 8.0)
            order = np.argsort(px)
            for rank, i in enumerate(order):
                x, y = px[i], py[i]
                if rank % 2 == 0:
                    offset, align = (6, 7), "left"
                else:
                    offset, align = (-6, -12), "right"
                ax.annotate(
                    "({}; {:.3f})".format(self.fmt(x), y),
                    (x, y),
                    textcoords="offset points",
                    xytext=offset,
                    ha=align,
                    fontsize=font_size,
                    zorder=4,
                )

        ax.set_xlim(-1.15, 1.15)
        ax.set_ylim(-0.15, math.pi + 0.3)
        ax.set_xticks([-1, -0.5, 0, 0.5, 1])
        ax.set_yticks([0, math.pi / 2, math.pi])
        ax.set_yticklabels(["0", "π/2", "π"])
        ax.set_xlabel("x")
        ax.set_ylabel("arccos x")
        ax.set_title("Funkcja arcus cosinus")
        ax.grid(True, color="#dddddd", linewidth=0.8)
        ax.legend(loc="upper right")
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def export_pdf(self):
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Zapisz jako PDF",
            defaultextension=".pdf",
            filetypes=[("Plik PDF", "*.pdf")],
            initialfile="arccos_wykres.pdf",
            initialdir=os.path.dirname(CSV_FILE),
        )
        if not path:
            return
        try:
            self.write_pdf(path)
        except OSError as error:
            messagebox.showerror("Błąd zapisu", "Nie udało się zapisać PDF:\n{}".format(error))
            return
        self.status.set("Zapisano PDF: " + path)

    def write_pdf(self, path):
        rows_per_page = 30
        with PdfPages(path) as pdf:
            pdf.savefig(self.figure)
            for start in range(0, len(self.points), rows_per_page):
                chunk = self.points[start:start + rows_per_page]
                fig = Figure(figsize=(8.27, 11.69))
                ax = fig.add_subplot(111)
                ax.axis("off")
                ax.set_title("Punkty {}-{}".format(start + 1, start + len(chunk)))
                cells = []
                for offset, x in enumerate(chunk):
                    rad = math.acos(x)
                    cells.append([
                        str(start + offset + 1),
                        self.fmt(x),
                        "{:.4f}".format(rad),
                        "{:.2f}".format(math.degrees(rad)),
                    ])
                table = ax.table(
                    cellText=cells,
                    colLabels=["Nr", "x", "arccos [rad]", "arccos [°]"],
                    loc="upper center",
                    cellLoc="center",
                )
                table.auto_set_font_size(False)
                table.set_fontsize(10)
                table.scale(1, 1.5)
                pdf.savefig(fig)

    def save_csv(self):
        try:
            unique = []
            seen = set()
            for x in self.points:
                key = round(float(x), 12)
                if key not in seen:
                    seen.add(key)
                    unique.append(float(x))
            with open(CSV_FILE, "w", newline="", encoding="utf-8-sig") as handle:
                writer = csv.writer(handle, delimiter=",")
                writer.writerow(["x", "y"])
                for x in unique:
                    writer.writerow([format(x, ".12g"), format(math.acos(x), ".12g")])
        except OSError as error:
            self.status.set("Nie udało się zapisać pliku CSV: {}".format(error))

    def save_csv_as(self):
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Zapisz jako CSV",
            defaultextension=".csv",
            filetypes=[("Plik CSV", "*.csv")],
            initialfile="punkty_arccos.csv",
            initialdir=os.path.dirname(CSV_FILE),
        )
        if not path:
            return
        global CSV_FILE
        CSV_FILE = path
        self.file_label.set("Plik CSV: " + CSV_FILE)
        self.save_csv()

    def open_csv(self):
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Otwórz plik CSV",
            filetypes=[("Plik CSV", "*.csv")],
            initialdir=os.path.dirname(CSV_FILE),
        )
        if not path:
            return
        global CSV_FILE
        CSV_FILE = path
        self.file_label.set("Plik CSV: " + CSV_FILE)
        self.load_csv()
        self.refresh()

    def load_csv(self):
        if not os.path.exists(CSV_FILE):
            return
        try:
            with open(CSV_FILE, "r", newline="", encoding="utf-8-sig") as handle:
                sample = handle.read(4096)
                handle.seek(0)
                try:
                    dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
                except csv.Error:
                    dialect = csv.excel
                rows = list(csv.reader(handle, dialect))

            if not rows:
                self.status.set("Plik CSV jest pusty.")
                return

            first = [str(value).strip().lower().replace(" ", "") for value in rows[0]]
            has_header = bool(first) and first[0] in ("x", "argument", "wartoscx")
            data_rows = rows[1:] if has_header else rows

            loaded = []
            seen = set()
            for number, row in enumerate(data_rows, start=(2 if has_header else 1)):
                if not row or all(not str(value).strip() for value in row):
                    continue
                try:
                    x = float(str(row[0]).strip().replace("\u00a0", "").replace(" ", "").replace(",", "."))
                except (ValueError, IndexError):
                    self.status.set("Wiersz {} CSV: wartość x nie jest liczbą.".format(number))
                    continue
                if math.isfinite(x) and -1 <= x <= 1:
                    key = round(x, 12)
                    if key not in seen:
                        seen.add(key)
                        loaded.append(x)

            self.points = loaded
            self.status.set("Wczytano punkty: {}".format(len(loaded)))
        except OSError as error:
            self.status.set("Nie udało się wczytać pliku CSV: {}".format(error))


def main():
    root = tk.Tk()
    ArccosApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
