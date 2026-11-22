"""Exploratory analysis of hotel booking cancellations.

Run from the repository root or notebooks/. The original CSV is not modified.
Outputs: summary tables, figures, and a Markdown report under reports/.
"""
from pathlib import Path
import calendar

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
DATA = ROOT / "data" / "hotel_bookings.csv"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
REPORTS.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

if not DATA.is_file():
    raise FileNotFoundError(f"Place hotel_bookings.csv in {DATA.parent}")
df = pd.read_csv(DATA)
if "is_canceled" not in df:
    raise ValueError("Required column is_canceled is missing.")
if df.is_canceled.isna().any() or not df.is_canceled.isin([0, 1]).all():
    raise ValueError("is_canceled must contain only 0 and 1 without missing values.")

print(f"Dataset: {df.shape[0]:,} rows x {df.shape[1]} columns")
dups = int(df.duplicated().sum())
print(f"Exact duplicate rows: {dups:,} ({df.duplicated().mean() * 100:.2f}%)")

quality = pd.DataFrame({
    "dtype": df.dtypes.astype(str),
    "missing": df.isna().sum(),
    "missing_pct": (df.isna().mean() * 100).round(2),
    "unique_values": df.nunique(dropna=True),
})
quality.to_csv(REPORTS / "jakosc_danych.csv", encoding="utf-8-sig")
print("\nData quality:")
print(quality.to_string())
print("\nDescriptive statistics:")
print(df.describe(include="all").T.to_string())

def cancellation_table(column, order=None):
    table = df.groupby(column, dropna=False)["is_canceled"].agg(
        bookings="size", cancellations="sum", rate="mean"
    )
    table["cancellation_rate_pct"] = (100 * table.pop("rate")).round(2)
    table = table.sort_values("cancellation_rate_pct", ascending=False)
    if order is not None:
        ordered = [value for value in order if value in table.index]
        table = table.reindex(ordered + [value for value in table.index if value not in order])
    return table

counts = df.is_canceled.value_counts().reindex([0, 1], fill_value=0)
shares = counts / len(df) * 100
status = pd.DataFrame({"bookings": counts, "share_pct": shares.round(2)},
                      index=["Not canceled", "Canceled"])
print("\nCancellation distribution:")
print(status.to_string())
ax = shares.plot.bar(color=["#3B82F6", "#F97316"], rot=0, ylim=(0, 100),
                     title="Booking cancellation status")
ax.set_ylabel("Bookings (%)")
ax.set_xlabel("")
for i, value in enumerate(shares):
    ax.text(i, value + 1, f"{value:.1f}%", ha="center")
plt.tight_layout()
plt.savefig(FIGURES / "01_status_rezerwacji.png", dpi=180, bbox_inches="tight")
plt.close()

config = {
    "hotel": ("Cancellation rate by hotel type", "02_anulowania_hotel.png"),
    "deposit_type": ("Cancellation rate by deposit type", "03_anulowania_depozyt.png"),
    "market_segment": ("Cancellation rate by market segment", "04_anulowania_segment.png"),
    "previous_cancellations": ("Cancellation rate by previous cancellations", "05_anulowania_wczesniejsze.png"),
    "total_of_special_requests": ("Cancellation rate by special requests", "06_anulowania_zyczenia.png"),
}
tables = {}
for column, (title, filename) in config.items():
    if column not in df:
        continue
    table = cancellation_table(column)
    tables[column] = table
    table.to_csv(REPORTS / f"anulowania_{column}.csv", encoding="utf-8-sig")
    plot_data = table.sort_values("cancellation_rate_pct")
    height = max(4, min(9, 0.38 * len(plot_data) + 1.5))
    fig, ax = plt.subplots(figsize=(9, height))
    sns.barplot(x=plot_data.cancellation_rate_pct, y=plot_data.index.astype(str),
                color="#4F86C6", ax=ax)
    ax.set(title=title, xlabel="Canceled bookings (%)", ylabel="")
    ax.set_xlim(0, 100)
    plt.tight_layout()
    plt.savefig(FIGURES / filename, dpi=180, bbox_inches="tight")
    plt.close()
    print(f"\n{title}:")
    print(table.to_string())

if "lead_time" in df:
    labels = ["0-7 days", "8-30 days", "31-90 days", "91-180 days", "181-365 days", ">365 days"]
    df["lead_time_group"] = pd.cut(df.lead_time, [-1, 7, 30, 90, 180, 365, np.inf], labels=labels)
    table = cancellation_table("lead_time_group", labels)
    tables["lead_time_group"] = table
    table.to_csv(REPORTS / "anulowania_lead_time.csv", encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(x=table.index.astype(str), y=table.cancellation_rate_pct, color="#4F86C6", ax=ax)
    ax.set(title="Cancellation rate by booking lead time",
           xlabel="Time from booking to arrival", ylabel="Canceled bookings (%)")
    ax.tick_params(axis="x", rotation=20)
    plt.tight_layout()
    plt.savefig(FIGURES / "07_anulowania_lead_time.png", dpi=180, bbox_inches="tight")
    plt.close()
    print("\nCancellation by lead time:")
    print(table.to_string())

if "arrival_date_month" in df:
    month_order = list(calendar.month_name)[1:]
    table = cancellation_table("arrival_date_month", month_order)
    tables["arrival_date_month"] = table
    table.to_csv(REPORTS / "anulowania_miesiac.csv", encoding="utf-8-sig")
    plot_data = table.dropna(subset=["bookings"])
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.barplot(x=plot_data.index, y=plot_data.cancellation_rate_pct, color="#4F86C6", ax=ax)
    ax.set(title="Cancellation rate by arrival month",
           xlabel="Arrival month", ylabel="Canceled bookings (%)")
    ax.tick_params(axis="x", rotation=35)
    plt.tight_layout()
    plt.savefig(FIGURES / "08_anulowania_miesiac.png", dpi=180, bbox_inches="tight")
    plt.close()
    print("\nCancellation by arrival month:")
    print(table.to_string())

def pct(value):
    return f"{value:.2f}%".replace(".", ",")

total = len(df)
canceled = int(df.is_canceled.sum())
cancel_rate = 100 * df.is_canceled.mean()
missing_cells = int(df.isna().sum().sum())
lines = [
    "# Analiza eksploracyjna anulowania rezerwacji", "",
    "## Cel i dane", "",
    "Celem analizy jest opisanie zbioru rezerwacji oraz sprawdzenie, jak odsetek anulowań różni się między wybranymi grupami. Zmienna is_canceled ma wartość 1 dla anulowania i 0 dla braku anulowania.",
    "Dane pochodzą ze zbioru Hotel Booking Demand Jessego Mostipaka w serwisie Kaggle. Datę pobrania należy uzupełnić zgodnie z faktyczną datą pobrania pliku.", "",
    f"Plik zawierał **{total:,} obserwacji** i **{df.shape[1]} zmiennych**.",
    f"Anulowano **{canceled:,} rezerwacji ({pct(cancel_rate)})**. W zbiorze było **{missing_cells:,} brakujących komórek** i **{dups:,} dokładnie powtórzonych wierszy**.",
    "Duplikatów nie usunięto automatycznie, ponieważ identyczność wszystkich pól sama nie przesądza o błędzie danych.", "",
    "## Zaobserwowane różnice", ""
]
descriptions = {
    "hotel": "rodzaju hotelu", "deposit_type": "rodzaju depozytu",
    "market_segment": "segmentu rynku", "previous_cancellations": "liczby wcześniejszych anulowań",
    "total_of_special_requests": "liczby specjalnych życzeń",
    "lead_time_group": "wyprzedzenia rezerwacji",
    "arrival_date_month": "miesiąca przyjazdu",
}
for column, description in descriptions.items():
    if column not in tables:
        continue
    table = tables[column]
    table = table[table.bookings >= 100]
    if table.empty:
        continue
    low = table.cancellation_rate_pct.idxmin()
    high = table.cancellation_rate_pct.idxmax()
    lines.append(
        f"- Dla {description} najwyższy odsetek odnotowano w grupie **{high}** "
        f"({pct(table.loc[high, 'cancellation_rate_pct'])}, n={int(table.loc[high, 'bookings']):,}), "
        f"a najniższy w grupie **{low}** "
        f"({pct(table.loc[low, 'cancellation_rate_pct'])}, n={int(table.loc[low, 'bookings']):,})."
    )
lines += [
    "", "Wyniki opisują współwystępowanie i nie dowodzą przyczynowości. Powyższe porównania pomijają grupy z mniej niż 100 obserwacjami, aby ograniczyć interpretację małych prób.", "",
    "## Wnioski dla modelowania", "",
    "Oba klasyfikatory należy ocenić na tym samym podziale danych, podając Accuracy, Precision, Recall, F1-score i macierz pomyłek. Z modelu należy wykluczyć reservation_status i reservation_status_date, które ujawniają wynik rezerwacji. Imputację, kodowanie i skalowanie dopasowuje się wyłącznie na zbiorze treningowym.", "",
    "## Źródło", "",
    "- Jesse Mostipak, Hotel Booking Demand, Kaggle. Datę pobrania należy uzupełnić.",
    "- Analizowany plik: data/hotel_bookings.csv.",
]
(REPORTS / "analiza_eksploracyjna.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\nSaved reports/analiza_eksploracyjna.md, summary tables and figures.")
