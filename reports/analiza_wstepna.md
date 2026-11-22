# Analiza wstępna anulowań rezerwacji hotelowych

Raport jest tworzony przez `notebooks/02_analiza_zaleznosci.py` z lokalnego CSV.
Zależności mają charakter opisowy i nie dowodzą przyczynowości.

## Dane i jakość

- Wiersze: **119 390**; kolumny źródłowe: **32**.
- Anulowania: **37.04%** (44 224 z 119 390).
- Identyczne wiersze: **31 994**; w EDA nie są automatycznie usuwane.
- Braków nie imputowano w analizie opisowej; w przygotowaniu modeli imputacja jest dopasowywana na train.

### Najczęstsze braki

| Zmienna   |   Braki |   Udział [%] |
|:----------|--------:|-------------:|
| company   |  112593 |  94.3069     |
| agent     |   16340 |  13.6862     |
| country   |     488 |   0.408744   |
| children  |       4 |   0.00335036 |

## Anulowania i najważniejsze cechy

### Udział zmiennej docelowej

|   is_canceled |   rezerwacje |   udział [%] |
|--------------:|-------------:|-------------:|
|             0 |        75166 |      62.9584 |
|             1 |        44224 |      37.0416 |

### Hotel

| Grupa        |   Rezerwacje |   Anulowane | Anulowane [%]   |
|:-------------|-------------:|------------:|:----------------|
| City Hotel   |        79330 |       33102 | 41.73%          |
| Resort Hotel |        40060 |       11122 | 27.76%          |

### Wyprzedzenie rezerwacji

| Grupa       |   Rezerwacje |   Anulowane | Anulowane [%]   |
|:------------|-------------:|------------:|:----------------|
| 0 dni       |         6345 |         430 | 6.78%           |
| 1–7 dni     |        13401 |        1472 | 10.98%          |
| 8–30 dni    |        18960 |        5283 | 27.86%          |
| 31–90 dni   |        29553 |       11141 | 37.70%          |
| 91–180 dni  |        26439 |       11821 | 44.71%          |
| 181–365 dni |        21544 |       11947 | 55.45%          |
| 366+ dni    |         3148 |        2130 | 67.66%          |

### ADR

ADR opisuje średnią cenę dobową rezerwacji. Pokazano statystyki oraz odsetek anulowań w kwartylach ceny.

| Statystyka   |         ADR |
|:-------------|------------:|
| count        | 119390      |
| mean         |    101.831  |
| std          |     50.5358 |
| min          |     -6.38   |
| 25%          |     69.29   |
| 50%          |     94.575  |
| 75%          |    126      |
| max          |   5400      |

| Grupa           |   Rezerwacje |   Anulowane | Anulowane [%]   |
|:----------------|-------------:|------------:|:----------------|
| (-6.381, 69.29] |        29870 |        9985 | 33.43%          |
| (69.29, 94.575] |        29825 |       11010 | 36.92%          |
| (94.575, 126.0] |        30511 |       11952 | 39.17%          |
| (126.0, 5400.0] |        29184 |       11277 | 38.64%          |

### Sezonowość: miesiąc przyjazdu

| Grupa       |   Rezerwacje |   Anulowane | Anulowane [%]   |
|:------------|-------------:|------------:|:----------------|
| styczeń     |         5929 |        1807 | 30.48%          |
| luty        |         8068 |        2696 | 33.42%          |
| marzec      |         9794 |        3149 | 32.15%          |
| kwiecień    |        11089 |        4524 | 40.80%          |
| maj         |        11791 |        4677 | 39.67%          |
| czerwiec    |        10939 |        4535 | 41.46%          |
| lipiec      |        12661 |        4742 | 37.45%          |
| sierpień    |        13877 |        5239 | 37.75%          |
| wrzesień    |        10508 |        4116 | 39.17%          |
| październik |        11160 |        4246 | 38.05%          |
| listopad    |         6794 |        2122 | 31.23%          |
| grudzień    |         6780 |        2371 | 34.97%          |

### Długość pobytu

Długość pobytu to suma nocy weekendowych i roboczych. Skrajne wartości zebrano w przedziale 15+.

| Grupa    |   Rezerwacje |   Anulowane | Anulowane [%]   |
|:---------|-------------:|------------:|:----------------|
| ≤0       |          715 |          35 | 4.90%           |
| 1        |        21020 |        5271 | 25.08%          |
| 2–3      |        54719 |       23514 | 42.97%          |
| 4–7      |        37679 |       13525 | 35.90%          |
| 8–14     |         4818 |        1636 | 33.96%          |
| 15+ nocy |          439 |         243 | 55.35%          |

### Rodzaj depozytu

| Grupa      |   Rezerwacje |   Anulowane | Anulowane [%]   |
|:-----------|-------------:|------------:|:----------------|
| No Deposit |       104641 |       29694 | 28.38%          |
| Non Refund |        14587 |       14494 | 99.36%          |
| Refundable |          162 |          36 | 22.22%          |

### Segment rynku

| Grupa         |   Rezerwacje |   Anulowane | Anulowane [%]   |
|:--------------|-------------:|------------:|:----------------|
| Aviation      |          237 |          52 | 21.94%          |
| Complementary |          743 |          97 | 13.06%          |
| Corporate     |         5295 |         992 | 18.73%          |
| Direct        |        12606 |        1934 | 15.34%          |
| Groups        |        19811 |       12097 | 61.06%          |
| Offline TA/TO |        24219 |        8311 | 34.32%          |
| Online TA     |        56477 |       20739 | 36.72%          |
| Undefined     |            2 |           2 | 100.00%         |

### Wcześniejsze anulowania

|   Grupa |   Rezerwacje |   Anulowane | Anulowane [%]   |
|--------:|-------------:|------------:|:----------------|
|       0 |       112906 |       38282 | 33.91%          |
|       1 |         6051 |        5714 | 94.43%          |
|       2 |          116 |          38 | 32.76%          |
|       3 |           65 |          20 | 30.77%          |
|       4 |           31 |           7 | 22.58%          |
|       5 |           19 |           2 | 10.53%          |
|       6 |           22 |           7 | 31.82%          |
|      11 |           35 |          10 | 28.57%          |
|      13 |           12 |          11 | 91.67%          |
|      14 |           14 |          14 | 100.00%         |
|      19 |           19 |          19 | 100.00%         |
|      21 |            1 |           1 | 100.00%         |
|      24 |           48 |          48 | 100.00%         |
|      25 |           25 |          25 | 100.00%         |
|      26 |           26 |          26 | 100.00%         |

### Liczba specjalnych życzeń

|   Grupa |   Rezerwacje |   Anulowane | Anulowane [%]   |
|--------:|-------------:|------------:|:----------------|
|       0 |        70318 |       33556 | 47.72%          |
|       1 |        33226 |        7318 | 22.02%          |
|       2 |        12969 |        2866 | 22.10%          |
|       3 |         2497 |         446 | 17.86%          |
|       4 |          340 |          36 | 10.59%          |
|       5 |           40 |           2 | 5.00%           |

## Uwagi do modelowania

- Wyklucz `reservation_status` i `reservation_status_date`: ujawniają końcowy wynik rezerwacji.
- Do prognozy w chwili rezerwacji wykluczono też zmienne powstające później: `booking_changes`, `days_in_waiting_list` i `assigned_room_type` (jeśli występują).
- Duplikaty są raportowane w EDA. Skrypt przygotowania danych usuwa identyczne wiersze przed podziałem, aby nie rozdzielić ich między train i test.
- Udziały dla małych grup są niestabilne; patrz liczebności w tabelach.
- Pliki CSV z tabelami znajdują się w `reports/tables/`, a wykresy w `reports/figures/`.
