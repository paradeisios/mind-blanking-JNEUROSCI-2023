# %%
from utils.config import *

import os
import numpy as np
import pandas as pd
import glob

from nipype import Node, Workflow, IdentityInterface, MapNode,SelectFiles, DataSink, Rename

from nipype.interfaces import fsl

from IPython.display import Image

import matplotlib.pyplot as plt
import seaborn as sns
# %%
masks = glob.glob(os.path.join(MASK_RES_DEST,"masks","*.nii.gz"))
masks

# %%
dfs = []

for ii,mask in enumerate(masks):

    print(f"Working on mask {mask}")
    res = np.zeros([31,4])

    for jj in range(1,5):

        templates = {"con": f'*/con_000{jj}.nii'}

        selectfiles = Node(SelectFiles(templates),name="selectfiles")
        selectfiles.inputs.base_directory = os.path.join(FIRST_LEVEL_DEST,"results")

        merge  = Node(fsl.Merge(),name='merge')
        merge.inputs.in_files = selectfiles.run().outputs.con
        merge.inputs.dimension = 't'

        fslmeants = Node(fsl.ImageMeants(),name='fslmeantsregion1')
        fslmeants.inputs.in_file = merge.run().outputs.merged_file
        fslmeants.inputs.mask = mask

        res[:,jj-1] = np.genfromtxt(fslmeants.run().outputs.out_file)

    df = pd.DataFrame(res,columns=["MB","SDep","SInd","Sens"])
    df = pd.melt(df)

    df["ROI"] = [mask.split("/")[-1].split("_")[0] for _ in range(df.shape[0]) ]

    dfs.append(df)
# %%
df = pd.concat(dfs)
df.rename(columns={"variable":"state"},inplace=True)

if not os.path.isdir(BEHAV_RES_DEST):
    os.makedirs(BEHAV_RES_DEST)
df.to_csv(os.path.join(BEHAV_RES_DEST,"beta.csv"))


# %%
