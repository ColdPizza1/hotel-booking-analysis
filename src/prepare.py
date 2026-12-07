import argparse, hashlib, json
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from .config import *
from .quality import clean
from .data_dictionary import ROWS

def main():
    p=argparse.ArgumentParser(); p.add_argument('--deduplicate',action='store_true',help='Opcjonalny eksperyment: usuń identyczne pełne rekordy'); a=p.parse_args()
    raw=pd.read_csv(SOURCE)
    expected={r[0] for r in ROWS} - {'total_nights'}
    if set(raw.columns)!=expected: raise ValueError(f'Niezgodny schemat CSV: {set(raw.columns)^expected}')
    if not raw[TARGET].isin([0,1]).all(): raise ValueError('Nieprawidłowa zmienna docelowa')
    df, audit=clean(raw,a.deduplicate)
    X=df.drop(columns=[TARGET,*LEAKAGE]); y=df[TARGET].astype(int)
    # Grupy ignorują depozyt, aby ten sam podział był uczciwy także bez tej cechy.
    groups=pd.util.hash_pandas_object(X.drop(columns='deposit_type'),index=False).astype(str).map(lambda s:'g'+s)
    splitter=StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=SEED)
    tr,te=next(splitter.split(X,y,groups))
    assert not set(groups.iloc[tr]) & set(groups.iloc[te])
    PROCESSED.mkdir(parents=True,exist_ok=True)
    full=X.assign(**{TARGET:y,GROUP:groups})
    for name,idx in [('train',tr),('test',te)]: full.iloc[idx].to_csv(PROCESSED/f'{name}.csv',index=False)
    summary={'schema_version':2,'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'source_rows':len(raw),'source_exact_duplicates':int(raw.duplicated().sum()),**audit,'rows_after_cleaning':len(df),'source_cancellation_rate':float(raw[TARGET].mean()),'cleaned_cancellation_rate':float(y.mean()),'train_rows':len(tr),'test_rows':len(te),'train_cancellation_rate':float(y.iloc[tr].mean()),'test_cancellation_rate':float(y.iloc[te].mean()),'group_overlap':0,'random_state':SEED,'features':list(X.columns),'excluded_leakage_columns':LEAKAGE,'group_definition':'hash of raw cleaned input features excluding deposit_type; before imputation','missing_values':'retained until model pipeline'}
    (PROCESSED/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8'); print(json.dumps(summary,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
