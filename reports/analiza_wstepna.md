# Wstępne wyniki analizy rezerwacji

Zestawienie pierwszego uruchomienia EDA na `hotel_bookings.csv`. Dane źródłowe pozostają lokalne. Pełny raport, w tym tabele ADR i długości pobytu, odtworzysz komendą `python notebooks/02_analiza_zaleznosci.py`.

## Dane i jakość

- 119 390 rezerwacji i 32 kolumny.
- 44 224 anulowania, czyli 37,04% zbioru.
- 31 994 identyczne wiersze (26,80%). EDA ich nie usuwa; skrypt przygotowania danych usuwa je przed podziałem train/test, aby identyczne rekordy nie znalazły się po obu stronach.
- Najwięcej braków występuje w `company` (112 593; 94,31%) i `agent` (16 340; 13,69%). Dalej `country` (488; 0,41%) i `children` (4).

## Anulowania według hotelu

| Hotel | Rezerwacje | Anulowane | Anulowane [%] |
|---|---:|---:|---:|
| City Hotel | 79 330 | 33 102 | 41,73 |
| Resort Hotel | 40 060 | 11 122 | 27,76 |

## Anulowania a wyprzedzenie rezerwacji

| Wyprzedzenie | Rezerwacje | Anulowane | Anulowane [%] |
|---|---:|---:|---:|
| 0 dni | 6 345 | 430 | 6,78 |
| 1–7 dni | 13 401 | 1 472 | 10,98 |
| 8–30 dni | 18 960 | 5 283 | 27,86 |
| 31–90 dni | 29 553 | 11 141 | 37,70 |
| 91–180 dni | 26 439 | 11 821 | 44,71 |
| 181–365 dni | 21 544 | 11 947 | 55,45 |
| 366+ dni | 3 148 | 2 130 | 67,66 |

Odsetek anulowań rósł w tym zbiorze wraz z dłuższym wyprzedzeniem rezerwacji. Jest to zależność opisowa, nie dowód przyczynowości.

## Sezonowość

Najwyższy odsetek anulowań odnotowano dla przyjazdów w czerwcu (41,46%), a najniższy w styczniu (30,48%). Wszystkie miesiące oraz wykres są odtwarzane przez skrypt EDA.

## Pozostałe zaobserwowane zależności

- Segment `Groups`: 61,06% anulowań (n=19 811); `Direct`: 15,34% (n=12 606).
- Jedno wcześniejsze anulowanie: 94,43% obecnych rezerwacji anulowano (n=6 051). Mniejsze grupy wymagają ostrożnej interpretacji.
- Brak specjalnych życzeń: 47,72% anulowań; jedno życzenie: 22,02%.
- Typ depozytu `Non Refund`: 99,36% anulowań (n=14 587); `No Deposit`: 28,38% (n=104 641).

## Zakres do odtworzenia

Skrypt `notebooks/02_analiza_zaleznosci.py` na lokalnym CSV generuje aktualny raport, tabele i wykresy dla ADR, długości pobytu, hotelu, lead_time, miesiąca przyjazdu oraz pozostałych cech.

## Ograniczenia i przekazanie do modeli

- Nie imputujemy braków przed eksploracją. W skrypcie przygotowania danych mediany są liczone wyłącznie na train, a kategorie brakujące dostają etykietę `__BRAK__`.
- `reservation_status` i `reservation_status_date` ujawniają końcowy status; są usuwane. Skrypt wyklucza też `booking_changes`, `days_in_waiting_list` i `assigned_room_type`, jeśli występują, jako cechy powstałe po rezerwacji.
- Wspólny podział modelowy jest stratified 80/20 z `random_state=42`; pliki `train.csv` i `test.csv` odtwarza każdy członek zespołu z tego samego oryginalnego CSV.
- Wyniki grup nie wskazują przyczyn anulowania. Małe grupy należy czytać razem z ich liczebnościami.
