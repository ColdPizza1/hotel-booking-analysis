import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from sklearn.inspection import permutation_importance
from .config import SEED

def chart(df,value,path,absolute=False):
    if absolute: top=df.assign(rank=df[value].abs()).nlargest(15,'rank').sort_values(value)
    else: top=df.nlargest(15,value).sort_values(value)
    fig,ax=plt.subplots(figsize=(10,6)); ax.barh(top.feature,top[value]); ax.set_xlabel(value); fig.tight_layout(); fig.savefig(path,dpi=140); plt.close(fig)

def extract(name,pipe,X,y,tables,figures,repeats=5,sample=5000):
    names=pipe.named_steps['preprocess'].get_feature_names_out(); model=pipe.named_steps['model']
    if name=='logistic_regression':
        df=pd.DataFrame({'feature':names,'coefficient':model.coef_[0]}); df['odds_ratio']=np.exp(np.clip(df.coefficient,-700,700)); df.to_csv(tables/f'{name}_coefficients.csv',index=False); chart(df,'coefficient',figures/f'{name}_coefficients.png',True)
    elif name=='random_forest':
        df=pd.DataFrame({'feature':names,'importance':model.feature_importances_}); df.to_csv(tables/f'{name}_impurity_importance.csv',index=False); chart(df,'importance',figures/f'{name}_impurity_importance.png')
    # Permutacja oryginalnej kolumny przed one-hot; próbka ogranicza czas obliczeń.
    if len(X)>sample:
        X=X.sample(sample,random_state=SEED); y=y.loc[X.index]
    result=permutation_importance(pipe,X,y,scoring='average_precision',n_repeats=repeats,random_state=SEED,n_jobs=1)
    df=pd.DataFrame({'feature':X.columns,'importance_mean':result.importances_mean,'importance_std':result.importances_std,'sample_rows':len(X),'repeats':repeats}).sort_values('importance_mean',ascending=False)
    df.to_csv(tables/f'{name}_permutation.csv',index=False); chart(df,'importance_mean',figures/f'{name}_permutation.png')
