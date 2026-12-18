"""Chronological evaluation of daily regional M3+ count forecasts. No fabricated catalogue."""
import argparse,json
import numpy as np
from scipy.special import gammaln
from sklearn.linear_model import PoissonRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from backend.core import get_json,events,USGS

def evaluate(counts):
    y=np.asarray(counts,dtype=float)
    if len(y)<60 or np.any(y<0):raise ValueError('Need at least 60 complete daily counts')
    X=np.array([[y[i-1],y[i-7:i].mean(),y[i-14:i].mean(),y[i-28:i].mean()] for i in range(28,len(y))]);target=y[28:];split=int(len(target)*.7)
    model=make_pipeline(StandardScaler(),PoissonRegressor(alpha=1,max_iter=1000));model.fit(X[:split],target[:split]);actual=target[split:]
    preds={'training_mean':np.full(len(actual),target[:split].mean()),'rolling_7day':X[split:,1],'poisson_regression':model.predict(X[split:])}
    def scores(rate):
        rate=np.maximum(rate,1e-8);prob=1-np.exp(-rate)
        return {'mean_negative_log_likelihood':float(np.mean(rate-actual*np.log(rate)+gammaln(actual+1))),'mae':float(np.mean(abs(actual-rate))),'brier_any_event':float(np.mean((prob-(actual>0))**2))}
    return {'train_days':split,'test_days':len(actual),'metrics':{k:scores(v) for k,v in preds.items()},'protocol':'One-day-ahead rolling observed lags, chronological 70/30 split, fixed hyperparameters; regional counts, not mainshock prediction.'}
def main():
    p=argparse.ArgumentParser();p.add_argument('--start',required=True);p.add_argument('--end',required=True);p.add_argument('--lat',type=float,required=True);p.add_argument('--lon',type=float,required=True);p.add_argument('--radius',type=float,default=100);p.add_argument('--min-mag',type=float,default=3);p.add_argument('--output',default='research-results.json');a=p.parse_args()
    start=np.datetime64(a.start,'D');end=np.datetime64(a.end,'D');n=int((end-start)/np.timedelta64(1,'D'))
    if n<60 or end>np.datetime64('today','D'):raise ValueError('Need at least 60 completed UTC days')
    counts=np.zeros(n,dtype=int);ids=set()
    for i in range(0,n,30):
        s=start+np.timedelta64(i,'D');e=min(end,s+np.timedelta64(30,'D'))
        rows=events(get_json(USGS,{'format':'geojson','starttime':str(s),'endtime':str(e),'latitude':a.lat,'longitude':a.lon,'maxradiuskm':a.radius,'minmagnitude':a.min_mag,'eventtype':'earthquake','limit':20000}))
        if len(rows)>=20000:raise RuntimeError('Catalogue limit; use smaller region or higher magnitude')
        for q in rows:
            j=int((np.datetime64(int(q['time']),'ms').astype('datetime64[D]')-start)/np.timedelta64(1,'D'))
            if 0<=j<n and q['id'] not in ids:counts[j]+=1;ids.add(q['id'])
    result={'query':vars(a),'counts':counts.tolist(),**evaluate(counts)};open(a.output,'w').write(json.dumps(result,indent=2));print(json.dumps(result['metrics'],indent=2))
if __name__=='__main__':main()
