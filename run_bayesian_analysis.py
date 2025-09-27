# %%
from utils.config import *

import numpy as np
import pandas as pd

import os

import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
import seaborn as sns

import pymc3 as pm
import arviz as az

from utils.bayesian_report import *

plt.style.use(["dark_background"])

# %%
nTune   = 5000
nSample = 10000
nChains = 4

colours = ['magenta', 'yellow', 'lime', 'aqua']


df = pd.read_csv(os.path.join(BEHAV_RES_DEST,"beta.csv"),index_col=0)

# %%

for roi in df.ROI.unique():
    
    data = df.loc[df.ROI==roi]
    data.dropna(inplace=True)
    data.ROI.unique()

    condition_indx, conditions = pd.factorize(data.state)

    with pm.Model() as model:
        
        #prior
        a            = pm.Normal("a",0,1,shape=len(conditions))
        condition_id = pm.intX(pm.Data("condition_id",condition_indx))
        mu           = pm.Deterministic("mu",a[condition_id])
        sigma        = pm.Exponential("sigma",1)
        
        #likelihood
        obs          = pm.Normal("obs",mu,sigma,observed=data.value)
        
        #sampling
        prior_check  = pm.sample_prior_predictive()
        trace        = pm.sample(nSample,tune=nTune,return_inferencedata=False,chains=nChains)

    res = np.round(gather_bayes_stats(trace,data),3)
    res.to_csv(os.path.join(BEHAV_RES_DEST,f"{roi}_bayes_posterior.csv"))

    with pm.Model() as null:
        
        a_null     = pm.Normal("a",0,1)
        sigma_null = pm.Exponential("sigma",1)
        
        obs_null   = pm.Normal("obs",a_null,sigma_null,observed=data.value)
        
        null_trace = pm.sample(nSample,tune=nTune,return_inferencedata=False,chains=nChains)

    comparison = np.round(gather_model_comparisons(model,null,trace,null_trace),3)

    comparison.to_csv(os.path.join(BEHAV_RES_DEST,f"{roi}_bayes_comparison.csv"))

        # %%
