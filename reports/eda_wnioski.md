# EDA — co widać w danych

Wczytany plik ma **119 390 rezerwacji i 32 kolumny**, tak jak podaje specyfikacja. Wiersze obejmują rezerwacje dwóch hoteli z lat 2015–2017.

## Anulowania

Anulowano **44 224 rezerwacje (37,04%)**. Pozostałe **75 166 (62,96%)** nie zostały anulowane.

| Hotel | Rezerwacje | Anulowane | Udział anulowań |
|---|---:|---:|---:|
| City Hotel | 79 330 | 33 102 | 41,73% |
| Resort Hotel | 40 060 | 11 122 | 27,77% |

W tym zbiorze City Hotel ma wyższy udział anulowań o około 14 punktów procentowych. To opis danych, więc nie zakładamy, że sam rodzaj hotelu jest przyczyną anulowania.

## Lead time

Wraz z dłuższym czasem między rezerwacją a przyjazdem rośnie udział anulowań:

| Lead time | Rezerwacje | Anulowane | Udział anulowań |
|---|---:|---:|---:|
| 0–7 dni | 19 746 | 1 902 | 9,63% |
| 8–30 dni | 18 960 | 5 283 | 27,86% |
| 31–90 dni | 29 553 | 11 141 | 37,70% |
| 91–180 dni | 26 439 | 11 821 | 44,71% |
| 181–365 dni | 21 544 | 11 947 | 55,45% |
| 366+ dni | 3 148 | 2 130 | 67,66% |

W ostatniej grupie rezerwacji jest mniej, więc jej wynik warto czytać z tą różnicą liczebności z tyłu głowy.

## Braki i duplikaty

Najwięcej braków ma kolumna company (112 593), potem agent (16 340), country (488) i children (4). Nie uzupełniamy tych wartości na oko. Przy modelowaniu imputację trzeba dopasować na danych treningowych.

Znaleźliśmy **31 994 identyczne wiersze**. Nie wyrzucamy ich automatycznie, bo zbiór nie ma identyfikatora rezerwacji i sam identyczny zestaw cech nie mówi, czy to błąd, czy dwie podobne rezerwacje.

Do modelowania pomijamy reservation_status i reservation_status_date, bo opisują końcowy status rezerwacji i zdradzają odpowiedź.
