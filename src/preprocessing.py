import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from .config import CATEGORICAL

def normalize_types(X):
    X=X.copy()
    for c in CATEGORICAL:
        if c in X:
            # CSV może odczytać identyfikatory jako liczby; jawnie traktujemy je jako kategorie.
            X[c]=X[c].map(lambda v: str(v) if not pd.isna(v) else np.nan).astype(object)
    return X

def preprocessor(X,scale=False):
    cat=[c for c in X if c in CATEGORICAL]; num=[c for c in X if c not in cat]
    steps=[('impute',SimpleImputer(strategy='median',keep_empty_features=True))]
    if scale: steps.append(('scale',StandardScaler()))
    return ColumnTransformer([('numeric',Pipeline(steps),num),('categorical',Pipeline([('impute',SimpleImputer(strategy='constant',fill_value='__BRAK__',keep_empty_features=True)),('encode',OneHotEncoder(handle_unknown='ignore'))]),cat)])
