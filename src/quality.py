"""Jawne reguły jakości; flagi diagnostyczne nie są automatycznie błędami."""
import pandas as pd
import numpy as np
from .config import TARGET
COUNTS = ['lead_time','stays_in_weekend_nights','stays_in_week_nights','adults','children','babies','previous_cancellations','previous_bookings_not_canceled','booking_changes','days_in_waiting_list','required_car_parking_spaces','total_of_special_requests']
def flags(df):
    guests = df[['adults','children','babies']].sum(axis=1, min_count=3)
    nights = df[['stays_in_weekend_nights','stays_in_week_nights']].sum(axis=1,min_count=2)
    dates = pd.to_datetime(df.arrival_date_year.astype(str)+' '+df.arrival_date_month+' '+df.arrival_date_day_of_month.astype(str), format='%Y %B %d', errors='coerce')
    return pd.DataFrame({'exact_duplicate_extra':df.duplicated(), 'zero_guests_known':guests.eq(0), 'zero_guests_assuming_missing_children_zero':df[['adults','children','babies']].fillna(0).sum(axis=1).eq(0), 'zero_nights':nights.eq(0), 'negative_adr':df.adr.lt(0), 'adr_above_1000_review':df.adr.gt(1000), 'invalid_arrival_date':dates.isna(), 'invalid_week':~df.arrival_date_week_number.between(1,53), 'invalid_status_date':pd.to_datetime(df.reservation_status_date,errors='coerce').isna(), 'invalid_target':~df[TARGET].isin([0,1]), 'invalid_repeated_guest':~df.is_repeated_guest.isin([0,1]), 'negative_or_fractional_count':((df[COUNTS]<0)| (df[COUNTS]%1!=0)&df[COUNTS].notna()).any(axis=1)},index=df.index)
def add_features(df):
    return df.assign(total_nights=df.stays_in_weekend_nights+df.stays_in_week_nights)
def clean(df, deduplicate=False):
    f=flags(df)
    remove=f[['zero_guests_known','invalid_arrival_date','invalid_week','invalid_target','invalid_repeated_guest','negative_or_fractional_count']].any(axis=1)
    if deduplicate: remove |= f.exact_duplicate_extra
    out=df.loc[~remove].copy()
    # Wartość ujemna może być korektą księgową; nie usuwamy całej obserwacji.
    out.loc[out.adr<0,'adr']=np.nan
    return add_features(out).reset_index(drop=True), {'rows_removed':int(remove.sum()),'negative_adr_replaced_with_missing':int((df.loc[~remove,'adr']<0).sum()),'deduplicate':deduplicate}
