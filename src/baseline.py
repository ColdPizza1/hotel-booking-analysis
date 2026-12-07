from sklearn.dummy import DummyClassifier
from sklearn.pipeline import Pipeline
from .preprocessing import preprocessor

def build(X):
    return Pipeline([('preprocess',preprocessor(X)),('model',DummyClassifier(strategy='most_frequent'))])
