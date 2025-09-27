# %%
import numpy as np
import os
import glob
import pandas as pd 

from nipype.interfaces import fsl
#%%

def gsr(mask, img):     
    # Inputs:     
    # # mask: address of the brain mask     
    # # img: address of the 4D functional data     
    # # outputs:    
    #  # gs: numpy array containing the global signal     
    import nibabel as nb     
    import numpy as np     
    mask = nb.load(mask).get_fdata()    
    img  = nb.load(img).get_fdata()     
    gs   = img[mask.astype(bool)].mean(axis=0)
    return gs
# %%
fmri_path = '/data/project/mb_resp/results_with_slice/fmri/preprocess'
mask_path = '/data/project/mb_resp/results_with_slice/fmri_masks/masks/'
out_path =  '/data/project/mb_resp/results_with_slice/gsr'
# %%
if not os.path.isdir(out_path):
    os.makedirs(out_path)

subs = [x for x in os.listdir(fmri_path) if len(x)==4]
subs

masks = ["addition","substraction"]
# %%

add_mask = os.path.join(mask_path,"addition.nii.gz")
sub_mask = os.path.join(mask_path,"substraction.nii.gz")


dfs = []

for sub in subs:

    print(sub)

    img      = glob.glob(os.path.join(fmri_path,sub,"smooth","*","*.nii"))[0]
    triggers = glob.glob(os.path.join(fmri_path,sub,"triggers","*.tsv"))[0]

    dftrg = pd.read_csv(triggers,sep="\t")
    dftrg = dftrg.loc[dftrg["state"]!="Err "]
    dftrg["state"] = dftrg["state"].str.replace(" ","")
    dftrg["onset"] = np.round(dftrg["onset"]).astype(int) - 4  #account for removed volumes

    state = np.repeat("rest",within_gsr.shape[0])

    for row in dftrg.iterrows():
        start,end = row[1].onset-5,row[1].onset #find where the event happend (5 volumes as per analysis)
        state[start:end]=row[1].state

    within_gsr  = gsr(mask=add_mask,img=img)
    outside_gsr = gsr(mask=sub_mask,img=img)
    
    df = pd.DataFrame({
                        "sub" : [sub for x in range(within_gsr.shape[0])],
                        "gsr_within" :within_gsr,
                        "gsr_outiside":outside_gsr,
                        "state":state
                      })
    
    dfs.append(df)
# %%

df = pd.concat(dfs)

# %%

df.mean()

# %%
