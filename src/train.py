"""Uruchom: python -m src.train. Test pozostaje poza dopasowaniem i CV."""
import argparse,json,time,hashlib,sys
from importlib.metadata import version
import joblib
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold,cross_validate
from sklearn.metrics import make_scorer,precision_score,recall_score,f1_score
from .config import *
from .preprocessing import normalize_types
from . import baseline,logistic_regression,random_forest
from .evaluation import metrics,plots
from .feature_importance import extract

def load():
    info=json.loads((PROCESSED/'summary.json').read_text(encoding='utf-8'))
    if info.get('schema_version')!=2: raise ValueError('Najpierw uruchom nowy skrypt 03_przygotowanie_danych.py')
    if SOURCE.exists() and info['source_sha256']!=hashlib.sha256(SOURCE.read_bytes()).hexdigest(): raise ValueError('Źródłowy CSV zmienił się; ponownie przygotuj dane')
    tr,te=[pd.read_csv(PROCESSED/f'{n}.csv',dtype={'agent':'string','company':'string',GROUP:'string'}) for n in ('train','test')]
    expected=set(info['features'])|{GROUP,TARGET}
    for d in (tr,te):
        if set(d)!=expected or d[GROUP].isna().any() or not d[TARGET].isin([0,1]).all(): raise ValueError('Nieprawidłowy schemat danych')
    if set(tr[GROUP])&set(te[GROUP]): raise ValueError('Przeciek grup train/test')
    return tr,te,info

def main():
    p=argparse.ArgumentParser(); p.add_argument('--folds',type=int,default=5); p.add_argument('--trees',type=int,default=100); p.add_argument('--jobs',type=int,default=-1); p.add_argument('--permutation-repeats',type=int,default=5); p.add_argument('--importance-sample',type=int,default=5000); p.add_argument('--variant',choices=['both','with_deposit','without_deposit'],default='both'); p.add_argument('--skip-importance',action='store_true'); p.add_argument('--output-tag',default='final'); a=p.parse_args()
    if not a.output_tag.replace('_','').replace('-','').isalnum(): p.error('Nieprawidłowy output-tag')
    if min(a.folds,a.trees,a.permutation_repeats,a.importance_sample)<1 or a.folds<2: p.error('Nieprawidłowe parametry')
    tr,te,info=load(); groups=tr[GROUP]; y=tr[TARGET]; yt=te[TARGET]
    cv=StratifiedGroupKFold(n_splits=a.folds,shuffle=True,random_state=SEED)
    splits=list(cv.split(tr,y,groups)); assert all(not set(groups.iloc[i])&set(groups.iloc[j]) for i,j in splits)
    scoring={'accuracy':'accuracy','precision':make_scorer(precision_score,zero_division=0),'recall':make_scorer(recall_score,zero_division=0),'f1':make_scorer(f1_score,zero_division=0),'roc_auc':'roc_auc','average_precision':'average_precision'}
    all_metrics=[]; all_cv=[]
    base=TABLES/'models'/a.output_tag; base.mkdir(parents=True,exist_ok=True)
    variants=['with_deposit','without_deposit'] if a.variant=='both' else [a.variant]
    for variant in variants:
        t=base/variant; f=FIGURES/'models'/a.output_tag/variant; m=MODELS/a.output_tag/variant
        for folder in (t,f,m): folder.mkdir(parents=True,exist_ok=True)
        drop=[TARGET,GROUP]+(['deposit_type'] if variant=='without_deposit' else [])
        X=normalize_types(tr.drop(columns=drop)); Xt=normalize_types(te.drop(columns=drop)); results=[]; predictions=pd.DataFrame({'actual':yt,'group_id':te[GROUP]})
        for name,pipe in [('dummy',baseline.build(X)),('logistic_regression',logistic_regression.build(X)),('random_forest',random_forest.build(X,a.trees,a.jobs))]:
            print(f'{variant}: {name} – CV',flush=True)
            scores=cross_validate(pipe,X,y,cv=splits,scoring=scoring,n_jobs=1,error_score='raise')
            for k in range(a.folds): all_cv.append({'variant':variant,'model':name,'fold':k+1,**{key:float(v[k]) for key,v in scores.items()}})
            start=time.perf_counter(); pipe.fit(X,y); elapsed=time.perf_counter()-start
            prob=pipe.predict_proba(Xt)[:,list(pipe.classes_).index(1)]; pred=pipe.predict(Xt)
            row={'variant':variant,'model':name,**metrics(yt,pred,prob),'fit_seconds':elapsed}; all_metrics.append(row); print(row,flush=True)
            results.append((name,pred,prob)); predictions[name+'_pred']=pred; predictions[name+'_prob']=prob
            joblib.dump(pipe,m/f'{name}.joblib',compress=3)
            if name!='dummy' and not a.skip_importance: extract(name,pipe,Xt,yt,t,f,a.permutation_repeats,a.importance_sample)
        predictions.to_csv(t/'predictions.csv',index=False); plots(results,yt,f)
    pd.DataFrame(all_metrics).to_csv(base/'test_metrics.csv',index=False)
    cvdf=pd.DataFrame(all_cv); cvdf.to_csv(base/'cv_folds.csv',index=False); cvdf.drop(columns='fold').groupby(['variant','model']).agg(['mean','std']).to_csv(base/'cv_summary.csv')
    (base/'experiment.json').write_text(json.dumps({'parameters':vars(a),'split':info,'threshold':0.5,'permutation_scoring':'average_precision','python':sys.version,'packages':{p:version(p) for p in ['pandas','numpy','scipy','scikit-learn','matplotlib','seaborn','joblib']}},indent=2,ensure_ascii=False),encoding='utf-8')
    print(f'Wyniki: {base}')
if __name__=='__main__': main()
