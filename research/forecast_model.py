"""Offline experimental model, not used by the application."""
import math
def omori_integral(a,b,c=.05,p=1.0):
    if not 0<=a<b or c<=0 or p<=0:raise ValueError('invalid time interval')
    return math.log((b+c)/(a+c)) if p==1 else ((b+c)**(1-p)-(a+c)**(1-p))/(1-p)
def forecast_counts(n,elapsed,horizon=1):
    """Gamma-Poisson posterior predictive for fixed Omori shape; not ETAS."""
    if n<0 or elapsed<=0 or horizon<=0:raise ValueError('invalid count or exposure')
    from scipy.stats import nbinom
    shape=1+n; rate=1+omori_integral(0,elapsed); exposure=omori_integral(elapsed,elapsed+horizon)
    prob=rate/(rate+exposure); dist=nbinom(shape,prob)
    return {'expected_count':float(dist.mean()),'probability_at_least_one':float(1-dist.pmf(0)),'predictive_interval_90':[int(dist.ppf(.05)),int(dist.ppf(.95))],'model':'Gamma-Poisson / fixed modified Omori p=1, c=0.05 day; prior Gamma(1,1)','warning':'Experimental regional event count, not an official aftershock forecast or safety warning.'}
