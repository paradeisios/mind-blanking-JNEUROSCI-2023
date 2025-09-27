# %% 
import os
import glob
import pandas as pd
import numpy as np

import statsmodels.api as sm
from statsmodels.formula.api import ols

import statsmodels.stats.api as sms

import seaborn as sns

#%% 
def calculate_framewise_displacement(dfpar):
    
    diff = (dfpar[:-1].values - dfpar[1:].values)
    fwd = diff[:,:3].sum(axis=1) + 50*(np.pi/180)*(diff[:,3:]).sum(axis=1)

    return pd.Series(fwd)


#%%
src  = "/data/project/mb_resp/results_with_slice/fmri/preprocess/"

rparams  = glob.glob(os.path.join(src,"*","realign","*","*.txt"))
triggers = glob.glob(os.path.join(src,"*","triggers","*.tsv"))

# %%

fwds     = []
matrices = []
states   = []

for param,trig in zip(rparams,triggers):

    #load all the data
    dfpar = pd.read_csv(param,sep="  ",names=["par1","par2","par3","par4","par5","par6"])
    dftrg = pd.read_csv(trig,sep="\t")

    #clean the trigger dataframe
    dftrg = dftrg.loc[dftrg["state"]!="Err "]
    dftrg["state"] = dftrg["state"].str.replace(" ","")
    dftrg["onset"] = np.round(dftrg["onset"]).astype(int) - 4  #account for removed volumes
    dftrg = dftrg.loc[dftrg.onset < dfpar.index.max()]

    #calculate displacement per subject
    fwd = calculate_framewise_displacement(dfpar)
    fwds.append(fwd)

    #create linear matrix
    matrix = pd.DataFrame(np.zeros((fwd.shape[0],5)),columns=["Intercept","State.MB","State.SInd","State.SDep","State.Sens"])
    
    matrix.iloc[:,0] = 1 #intercept

    for row in dftrg.iterrows():
        start,end = row[1].onset-5,row[1].onset #find where the event happend (5 volumes as per analysis)
        col = matrix.columns.str.contains(row[1].state) #find event column
        matrix.iloc[start:end,col] = 1

    matrices.append(matrix)

    assert matrix.shape[0] == fwd.shape[0] #sanity check

    states.append(dftrg["state"]) #for plotting

# %%

fwd    = pd.concat(fwds)
matrix = pd.concat(matrices) 

assert matrix.shape[0] == fwd.shape[0] #sanity check
# %%

res = sm.OLS(fwd, matrix).fit()
print(res.summary())


# %%
m1 = matrix.copy()
m1.drop(columns=["Intercept"],inplace=True)
#m1 = m1.loc[(m1!=0).any(axis=1)]

for col in m1.columns:

    dict = {1.0:col}
    m1 = m1.replace({col:dict})
    
m1 = m1.astype(str).sum(axis=1).str.replace("0.0","").replace("",-1)
dfplot = pd.concat([m1,fwd],axis=1)

dfplot = dfplot.loc[dfplot[0]!=-1]
dfplot.rename(columns={0:"State",1:"FWD"},inplace=True)

# %%
sns.boxplot(data=dfplot,x="State",y="FWD")

#%%
dfs =[]

for trig in triggers:

    dftrg = pd.read_csv(trig,sep="\t")

    #clean the trigger dataframe
    dftrg = dftrg.loc[dftrg["state"]!="Err "]
    dftrg["state"] = dftrg["state"].str.replace(" ","")
    dftrg["onset"] = np.round(dftrg["onset"]).astype(int) - 4  #account for removed volumes
    sub = trig.split('/')[7]

    dftrg["sub"] = [sub for x in range(dftrg.shape[0])]

    dfs.append(dftrg)

df = pd.concat(dfs)
# %%
dfs = []
for group in df.groupby("sub"):

    prop = (group[1]["state"].value_counts() / group[1]["state"].value_counts().sum()).values
    state = group[1]["state"].value_counts().index.values
    sub   = [group[0] for x in range(4)]


    temp = pd.DataFrame({"sub":sub,"state":state,"prop":prop})

    dfs.append(temp)

df = pd.concat(dfs)

# %%

state = "Sens"
vals  = fwd[(matrix[f"State.{state}"] == 1)]

print(f"MU =", np.round(vals.mean(),3))
print(f"SD =", np.round(vals.std(),3))
print(f"CI =", np.round(sms.DescrStatsW(vals).tconfint_mean(),3))

# %%
