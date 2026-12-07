import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import (accuracy_score,precision_score,recall_score,f1_score,roc_auc_score,average_precision_score,ConfusionMatrixDisplay,RocCurveDisplay,PrecisionRecallDisplay,confusion_matrix)

def metrics(y,p,prob):
    tn,fp,fn,tp=confusion_matrix(y,p,labels=[0,1]).ravel()
    return dict(accuracy=accuracy_score(y,p),precision=precision_score(y,p,zero_division=0),recall=recall_score(y,p,zero_division=0),f1=f1_score(y,p,zero_division=0),roc_auc=roc_auc_score(y,prob),average_precision=average_precision_score(y,prob),tn=tn,fp=fp,fn=fn,tp=tp)

def plots(results,y,folder):
    fig_r,ax_r=plt.subplots(); fig_p,ax_p=plt.subplots()
    for name,p,prob in results:
        fig,ax=plt.subplots(); ConfusionMatrixDisplay.from_predictions(y,p,labels=[0,1],display_labels=['Nieanulowana','Anulowana'],ax=ax,colorbar=False); ax.set_title(name); fig.tight_layout(); fig.savefig(folder/f'confusion_{name}.png',dpi=140); plt.close(fig)
        RocCurveDisplay.from_predictions(y,prob,name=name,ax=ax_r); PrecisionRecallDisplay.from_predictions(y,prob,name=name,ax=ax_p)
    ax_r.plot([0,1],[0,1],'--',color='gray'); ax_p.axhline(y.mean(),linestyle='--',color='gray'); ax_r.legend(); ax_p.legend()
    for fig,name in [(fig_r,'roc'),(fig_p,'precision_recall')]: fig.tight_layout(); fig.savefig(folder/f'{name}.png',dpi=150); plt.close(fig)
