import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from itertools import combinations
from .config import *
from .quality import flags, add_features
from .data_dictionary import dictionary

def cramers_v(x,y):
    """V Craméra z korektą obciążenia dla tabel o wielu kategoriach."""
    t=pd.crosstab(x,y); n=t.to_numpy().sum(); r,k=t.shape
    if n<=1 or min(r,k)<2: return np.nan
    chi=chi2_contingency(t,correction=False)[0]
    phi=max(0,chi/n-(k-1)*(r-1)/(n-1)); den=min(k-1-(k-1)**2/(n-1),r-1-(r-1)**2/(n-1))
    return np.sqrt(phi/den) if den>0 else np.nan

def save_heatmap(m,name,center=None):
    fig,ax=plt.subplots(figsize=(max(9,len(m)*.65),max(7,len(m)*.55)))
    sns.heatmap(m,ax=ax,cmap='vlag' if center is not None else 'viridis',vmin=-1 if center is not None else 0,vmax=1,center=center,annot=True,fmt='.2f',annot_kws={'size':7},square=True)
    ax.set_title(name); fig.tight_layout(); fig.savefig(FIGURES/'extended'/f'{name}.png',dpi=150); plt.close(fig)

def main():
    t=TABLES/'extended'; f=FIGURES/'extended'; t.mkdir(parents=True,exist_ok=True); f.mkdir(parents=True,exist_ok=True)
    raw=pd.read_csv(SOURCE); df=add_features(raw); d=dictionary(df); d.to_csv(t/'data_dictionary.csv',index=False)
    pd.DataFrame({'missing':df.isna().sum(),'missing_pct':df.isna().mean()*100,'unique_nonmissing':df.nunique()}).to_csv(t/'missing_and_unique.csv')
    fl=flags(raw); pd.DataFrame({'count':fl.sum(),'pct':fl.mean()*100}).to_csv(t/'quality_flags.csv'); fl.loc[fl.any(axis=1)].to_csv(t/'quality_flagged_rows.csv',index_label='source_row_zero_based')
    pd.DataFrame([{'variant':'original','rows':len(raw),'cancellation_rate':raw[TARGET].mean()},{'variant':'exact_deduplicated','rows':len(raw.drop_duplicates()),'cancellation_rate':raw.drop_duplicates()[TARGET].mean()}]).to_csv(t/'deduplication_impact.csv',index=False)
    numeric=d.loc[d.statistical_type.isin(['dyskretna','ciągła','dyskretna cykliczna']),'variable'].tolist()
    cats=[c for c in df if c not in numeric]; df[numeric].describe().T.to_csv(t/'numeric_statistics.csv')
    iqr=[]; counts=[]
    for c in numeric:
        x=df[c].dropna(); q1,q3=x.quantile([.25,.75]); width=q3-q1; lo,hi=q1-1.5*width,q3+1.5*width
        iqr.append({'variable':c,'q1':q1,'q3':q3,'lower':lo,'upper':hi,'outliers':int(((x<lo)|(x>hi)).sum()),'iqr_zero':width==0})
        fig,ax=plt.subplots(1,2,figsize=(11,4)); ax[0].hist(x,bins=40); ax[0].set_ylabel('Liczebność'); ax[0].set_title('Histogram (pełny zakres)'); ax[1].boxplot(x,vert=False); ax[1].set_title('Boxplot'); fig.suptitle(c); fig.tight_layout(); fig.savefig(f/f'distribution_{c}.png',dpi=120); plt.close(fig)
    pd.DataFrame(iqr).to_csv(t/'iqr_outliers.csv',index=False)
    for c in cats:
        vc=df[c].astype('string').fillna('__BRAK__').value_counts(); counts.extend({'variable':c,'category':str(k),'count':v,'pct':v/len(df)*100} for k,v in vc.items())
        top=vc.iloc[:20].copy()
        if len(vc)>20: top.loc['[pozostałe kategorie]']=vc.iloc[20:].sum()
        fig,ax=plt.subplots(figsize=(9,5)); top.sort_values().plot.barh(ax=ax); ax.set_title(c+' (maks. 20 kategorii + reszta)'); ax.set_xlabel('Liczebność'); fig.tight_layout(); fig.savefig(f/f'distribution_{c}.png',dpi=120); plt.close(fig)
    pd.DataFrame(counts).to_csv(t/'categorical_frequencies.csv',index=False)
    # Macierze dotyczą tylko potencjalnych wejść, nie celu i nie wykluczonych cech.
    inputs=df.drop(columns=[TARGET,*LEAKAGE]); num=[c for c in numeric if c in inputs]; cat=[c for c in CATEGORICAL if c in inputs]
    pearson=inputs[num].corr(method='pearson'); pearson.to_csv(t/'pearson.csv'); save_heatmap(pearson,'pearson',0)
    values=inputs[cat].astype('string').fillna('__BRAK__'); v=pd.DataFrame(np.nan,index=cat,columns=cat)
    for c in cat: v.loc[c,c]=1 if values[c].nunique()>1 else np.nan
    for a,b in combinations(cat,2): v.loc[a,b]=v.loc[b,a]=cramers_v(values[a],values[b])
    v.to_csv(t/'cramers_v.csv'); save_heatmap(v,'cramers_v')
    print(f'EDA: {t} oraz {f}')
if __name__=='__main__': main()
