from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from .preprocessing import preprocessor
from .config import SEED

def build(X):
    return Pipeline([('preprocess',preprocessor(X,scale=True)),('model',LogisticRegression(C=1,max_iter=2000,random_state=SEED))])
