"""Słownik semantyczny, niezależny od typów technicznych pandas."""
import pandas as pd
from .config import LEAKAGE, TARGET
# nazwa, znaczenie, typ statystyczny, kodowanie
ROWS = [
('hotel','Typ hotelu','nominalna','City Hotel / Resort Hotel'),
('is_canceled','Czy rezerwacja została anulowana','binarna','0 = nie, 1 = tak'),
('lead_time','Wyprzedzenie rezerwacji','dyskretna','dni'),
('arrival_date_year','Rok planowanego przyjazdu','dyskretna','rok'),
('arrival_date_month','Miesiąc planowanego przyjazdu','nominalna cykliczna','angielska nazwa miesiąca'),
('arrival_date_week_number','Numer tygodnia przyjazdu','dyskretna cykliczna','1–53'),
('arrival_date_day_of_month','Dzień miesiąca przyjazdu','dyskretna cykliczna','1–31'),
('stays_in_weekend_nights','Liczba noclegów weekendowych','dyskretna','liczba >= 0'),
('stays_in_week_nights','Liczba noclegów w tygodniu','dyskretna','liczba >= 0'),
('adults','Liczba dorosłych','dyskretna','liczba >= 0'),
('children','Liczba dzieci','dyskretna','liczba >= 0'),
('babies','Liczba niemowląt','dyskretna','liczba >= 0'),
('meal','Rodzaj wyżywienia','nominalna','BB, HB, FB, SC, Undefined'),
('country','Kraj pochodzenia','nominalna','kod kraju'),
('market_segment','Segment rynku','nominalna','etykieta segmentu'),
('distribution_channel','Kanał dystrybucji','nominalna','etykieta kanału'),
('is_repeated_guest','Czy klient powracający','binarna','0 = nie, 1 = tak'),
('previous_cancellations','Wcześniejsze anulowania klienta','dyskretna','liczba >= 0'),
('previous_bookings_not_canceled','Wcześniejsze nieanulowane rezerwacje','dyskretna','liczba >= 0'),
('reserved_room_type','Zarezerwowany typ pokoju','nominalna','anonimowy kod'),
('assigned_room_type','Przydzielony typ pokoju','nominalna','anonimowy kod'),
('booking_changes','Liczba zmian rezerwacji','dyskretna','liczba >= 0'),
('deposit_type','Rodzaj depozytu','nominalna','No Deposit / Non Refund / Refundable'),
('agent','Identyfikator agenta','nominalna','kod, brak może oznaczać brak agenta'),
('company','Identyfikator firmy','nominalna','kod, brak może oznaczać brak firmy'),
('days_in_waiting_list','Czas na liście oczekujących','dyskretna','dni'),
('customer_type','Typ klienta/rezerwacji','nominalna','Contract / Group / Transient / Transient-Party'),
('adr','Średnia stawka dobowa','ciągła','wartość pieniężna; waluta nieokreślona w CSV'),
('required_car_parking_spaces','Wymagane miejsca parkingowe','dyskretna','liczba >= 0'),
('total_of_special_requests','Liczba specjalnych życzeń','dyskretna','liczba >= 0'),
('reservation_status','Końcowy status rezerwacji','nominalna','Canceled / Check-Out / No-Show'),
('reservation_status_date','Data końcowego statusu','czasowa','YYYY-MM-DD'),
('total_nights','Łączna liczba noclegów (cecha pochodna)','dyskretna','suma noclegów weekendowych i tygodniowych'),
]
def dictionary(df):
    out = pd.DataFrame(ROWS, columns=['variable','meaning_pl','statistical_type','encoding'])
    out['pandas_dtype'] = out.variable.map(df.dtypes.astype(str))
    out['model_role'] = out.variable.map(lambda x: 'target' if x == TARGET else 'excluded_leakage' if x in LEAKAGE else 'feature_optional' if x == 'deposit_type' else 'feature')
    return out
