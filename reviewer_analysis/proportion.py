#%%
import os
import glob
import pandas as pd
import numpy as np

import sys
sys.path.insert(0,'/home/boulakispar/Documents/GitLab/mb_activation/')

from utils.config import *
from utils.utils import *

src  = "/data/project/mb_resp/results_with_slice/fmri/preprocess/"
triggers = glob.glob(os.path.join(src,"*","triggers","*.tsv"))

# %%
subs  = []
props = []

for trig in triggers:

    subs.append(trig.split("/")[7])

    df = pd.read_csv(trig,sep="\t")
    df = df.loc[df["state"]!="Err "]
    df["state"] = df["state"].str.replace(" ","")

    propx = df.loc[df["state"]=="MB"].shape[0] / df.loc[df["state"]!="MB"].shape[0]
    props.append(propx)

# %%

prop = .08
subject_list = np.array(subs)[np.array(props)>prop]
print(subject_list.shape)
# %%

cons = glob.glob()