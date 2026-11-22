"""Create a cleaned, model-ready CSV while preserving observations."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "hotel_bookings.csv"
DEFAULT_OUTPUT = ROOT / "data" / "processed" / "hotel_bookings_clean.csv"
LEAKAGE_COLUMNS = ["reservation_status", "reservation_status_date"]
INTEGER_COLUMNS = [
    "is_canceled", "is_repeated_guest", "adults", "children", "babies",
    "stays_in_weekend_nights", "stays_in_week_nights", "booking_changes",
    "agent", "company", "previous_cancellations", "previous_bookings_not_canceled",
    "required_car_parking_spaces", "total_of_special_requests", "arrival_date_year",
    "arrival_date_day_of_month", "lead_time", "days_in_waiting_list",
]

def clean_frame(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Normalize known types and report quality issues without dropping rows."""
    original_rows = len(frame)
    source_columns = list(frame.columns)
    duplicate_count = int(frame.duplicated().sum())
    work = frame.copy()
    conversions = {}
    for column in INTEGER_COLUMNS:
        if column in work.columns:
            before = int(work[column].notna().sum())
            numeric = pd.to_numeric(work[column], errors="coerce")
            fractional = numeric.notna() & ((numeric % 1) != 0)
            invalid = int(work[column].notna().sum() - numeric.notna().sum()) + int(fractional.sum())
            numeric = numeric.mask(fractional)
            work[column] = numeric.astype("Int64")
            conversions[column] = {"invalid_or_fractional_to_missing": invalid, "nonmissing_before": before}
    if "adr" in work.columns:
        before = int(work["adr"].notna().sum())
        numeric = pd.to_numeric(work["adr"], errors="coerce")
        conversions["adr"] = {"invalid_to_missing": int(before - numeric.notna().sum()), "nonmissing_before": before}
        work["adr"] = numeric.astype("Float64")
    if "reservation_status_date" in work.columns:
        before = int(work["reservation_status_date"].notna().sum())
        parsed = pd.to_datetime(work["reservation_status_date"], format="%Y-%m-%d", errors="coerce")
        conversions["reservation_status_date"] = {"invalid_date_to_missing": int(before - parsed.notna().sum()), "nonmissing_before": before}
        work["reservation_status_date"] = parsed

    quality = {}
    for column in ["lead_time", "adults", "children", "babies", "stays_in_weekend_nights",
                   "stays_in_week_nights", "previous_cancellations", "previous_bookings_not_canceled",
                   "booking_changes", "days_in_waiting_list", "required_car_parking_spaces",
                   "total_of_special_requests"]:
        if column in work.columns:
            quality[f"{column}_ujemne"] = int((work[column] < 0).fillna(False).sum())
    if "adr" in work.columns:
        quality["adr_ujemne"] = int((work["adr"] < 0).fillna(False).sum())
    if {"adults", "children", "babies"} <= set(work.columns):
        no_guests = work[["adults", "children", "babies"]].fillna(0).sum(axis=1) == 0
        quality["rezerwacje_bez_gosci"] = int(no_guests.sum())
    if "is_canceled" in work.columns:
        quality["is_canceled_poza_0_1"] = int((~work["is_canceled"].isin([0, 1])).sum())

    removed_leakage = [column for column in LEAKAGE_COLUMNS if column in work.columns]
    model_ready = work.drop(columns=removed_leakage)
    audit = {
        "wiersze_wejściowe": original_rows, "wiersze_wyjściowe": len(model_ready),
        "kolumny_wejściowe": len(source_columns), "kolumny_wyjściowe": len(model_ready.columns),
        "dokładne_duplikaty_przed_czyszczeniem": duplicate_count, "usunięte_wiersze": 0,
        "usunięte_kolumny_przecieku": removed_leakage, "konwersje_typów": conversions,
        "potencjalne_problemy_jakości": quality,
        "braki_po_czyszczeniu": work.isna().sum().astype(int).to_dict(),
        "decyzje": [
            "Nie usuwano wierszy ani dokładnych duplikatów: brak klucza rezerwacji nie pozwala odróżnić kopii błędnych od rzeczywistych rezerwacji.",
            "Wartości nieznane pozostawiono jako braki; imputację do modelowania należy dopasować wyłącznie na zbiorze treningowym.",
            "Nieliczbowe lub ułamkowe wartości w kolumnach licznikowych konwertowano do braków i raportowano.",
            "reservation_status i reservation_status_date usunięto z pliku gotowego do modelowania, ponieważ ujawniają wynik rezerwacji.",
            "Wartości potencjalnie nietypowe raportowane są bez automatycznego usuwania i wymagają uzasadnienia domenowego.",
        ],
    }
    return model_ready, audit

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if not args.input.is_file():
        raise FileNotFoundError(f"Nie znaleziono {args.input}. Pobierz hotel_bookings.csv z Kaggle i zapisz w data/.")
    raw = pd.read_csv(args.input)
    cleaned, audit = clean_frame(raw)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(args.output, index=False)
    audit_path = args.output.with_name("cleaning_audit.json")
    audit_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Zapisano zbiór modelowy: {args.output}")
    print(f"Zapisano raport jakości: {audit_path}")
    print(f"Wiersze zachowane: {len(cleaned):,}/{len(raw):,}")
    print(f"Kolumny usunięte z powodu wycieku: {', '.join(audit['usunięte_kolumny_przecieku']) or 'brak'}")

if __name__ == "__main__":
    main()
