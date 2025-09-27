import numpy as np
import pandas as pd

import pymc3 as pm
import arviz as az


def gather_bayes_stats(trace,df):
    
    names,meds,stds,hdi_low,hdi_high = [],[],[],[],[]

    for ii in range(trace["a"].shape[1]):

        names.append(df.state.unique()[ii])
        meds.append(np.median(trace["a"][:,ii]))
        stds.append(trace["a"][:,ii].std())
        hdi_low.append(az.hdi(trace["a"][:,ii],hdi_prob=.95)[0])
        hdi_high.append(az.hdi(trace["a"][:,ii],hdi_prob=.95)[1])

    names.append("MB-All")
    total = trace["a"][:,0] - trace["a"][:,1:].mean()
    meds.append(np.median(total))
    stds.append(total.std())
    hdi_low.append(az.hdi(total,hdi_prob=.95)[0])
    hdi_high.append(az.hdi(total,hdi_prob=.95)[1])

    for jj in range(1,trace["a"].shape[1]):
        names.append(f'MB-{df.state.unique()[jj]}')
        diff = trace["a"][:,0] - trace["a"][:,jj]
        meds.append(np.median(diff))
        stds.append(diff.std())
        hdi_low.append(az.hdi(diff,hdi_prob=.95)[0])
        hdi_high.append(az.hdi(diff,hdi_prob=.95)[1])

    temp = pd.DataFrame({"Contrast"   :  names,
                         "Median"     :  meds,
                         "SD"         :  stds,
                         "HDI (.025)" :  hdi_low,
                         "HDI (.975)" :  hdi_high})

    return temp

def gather_model_comparisons(m1,null,trace,null_trace):
    
    waic_model = az.waic(trace)[0]
    waic_null  = az.waic(null_trace)[0]
    
    loo_model  = az.loo(trace)[0]
    loo_null   = az.loo(null_trace)[0]

    
    names = ["Fitted","Null"]
    
    return pd.DataFrame({
                         "Models" : names,
                         "WAIC"   : [waic_model,waic_null],
                         "LOO"    : [loo_model,loo_null]
                         })
    
