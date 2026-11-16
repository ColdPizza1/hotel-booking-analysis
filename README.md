# Analiza anulowania rezerwacji hotelowych
Projekt z przedmiotu Metody analizy i eksploracji danych.

## Cel
Analiza cech związanych z anulowaniem rezerwacji oraz porównanie dwóch modeli klasyfikacji binarnej. Zmienna docelowa: `is_canceled` (0 — brak anulowania, 1 — anulowanie).

## Zakres pracy
- **Miłosz Kucza:** analiza wstępna, braki i statystyki, analiza zależności, wykresy i opis wyników.
- **Pozostała część zespołu — przydział do ustalenia:** przygotowanie danych do modeli, dwa modele klasyfikacyjne, ocena i porównanie.
- Każda osoba opisuje swoją część sprawozdania. Końcowe wnioski i skład dokumentu ustalamy wspólnie.

## Struktura
- `data/` — instrukcja pobrania danych; CSV przechowujemy lokalnie.
- `notebooks/01_analiza_danych.ipynb` — notebook startowy analizy Miłosza.
- `notebooks/` — tu powstaną osobne notebooki przygotowania danych i modeli.
- `reports/` — sprawozdanie i opis wyników.
- `reports/figures/` — wykresy do sprawozdania.
- `requirements.txt` — biblioteki projektu.

## Uruchomienie lokalne
Potrzebny jest Python 3.11 lub 3.12 oraz Git.

```bash
git clone https://github.com/ColdPizza1/hotel-booking-analysis.git
cd hotel-booking-analysis
python -m venv .venv
```

Aktywacja w Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

Aktywacja w macOS/Linux:
```bash
source .venv/bin/activate
```

Następnie:
```bash
python -m pip install -r requirements.txt
jupyter lab
```

Pobierz CSV zgodnie z [instrukcją danych](data/README.md), otwórz notebook i uruchamiaj komórki od góry. Notebook zawiera kod startowy; nie ma jeszcze wyników pełnej analizy.

## Współpraca
Każdy pracuje w swoim notebooku. Przed pracą pobieramy zmiany (`git pull`), zapisujemy małe, opisane commity i wysyłamy je przez `git push`. Nie edytujemy równocześnie tego samego notebooka. Przy większych zmianach używamy osobnych gałęzi i pull requestów.

## Wspólne ustalenia przed modelowaniem
- Te same wiersze treningowe/testowe i ten sam `random_state` dla obu modeli.
- Wykluczenie wycieku informacji, w szczególności `reservation_status` i `reservation_status_date`.
- Imputacja, kodowanie i skalowanie dopasowane tylko na treningu.
- Porównanie Accuracy, Precision, Recall, F1-score i macierzy pomyłek.
- Uzasadnienie decyzji o duplikatach i nietypowych rekordach; bez automatycznego usuwania.
