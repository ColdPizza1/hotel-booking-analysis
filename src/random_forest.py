from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from .preprocessing import preprocessor
from .config import SEED

def build(X,trees=100,jobs=-1):
    return Pipeline([('preprocess',preprocessor(X)),('model',RandomForestClassifier(n_estimators=trees,max_depth=15,min_samples_leaf=2,random_state=SEED,n_jobs=jobs))])
