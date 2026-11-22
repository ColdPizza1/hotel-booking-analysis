"""Download the official Kaggle dataset into the repository's ignored data folder."""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from kagglehub import dataset_download

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "data" / "hotel_bookings.csv"
DATASET = "jessemostipak/hotel-booking-demand"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--force", action="store_true", help="Replace an existing CSV file.")
    args = parser.parse_args()

    if args.output.exists() and not args.force:
        raise FileExistsError(
            f"Plik już istnieje: {args.output}. Użyj --force, aby świadomie go zastąpić."
        )

    print(f"Pobieranie zbioru Kaggle: {DATASET}")
    downloaded_dir = Path(dataset_download(DATASET))
    candidates = list(downloaded_dir.rglob("hotel_bookings.csv"))
    if len(candidates) != 1:
        found = "\n".join(str(path) for path in downloaded_dir.rglob("*.csv"))
        raise FileNotFoundError(
            "Oczekiwano dokładnie jednego pliku hotel_bookings.csv w pobranym zbiorze. "
            f"Znalezione pliki CSV:\n{found or '(brak)'}"
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(candidates[0], args.output)
    print(f"Zapisano plik: {args.output}")
    print("Plik danych pozostaje lokalny i jest ignorowany przez Git.")


if __name__ == "__main__":
    main()
