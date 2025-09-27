# %%
from utils.config import *

import os
import numpy as np
import pandas as pd

from nipype import Node, Workflow, IdentityInterface, MapNode,SelectFiles, DataSink, Rename

from nipype.interfaces import fsl

from IPython.display import Image

# %%

for roi,coords in COORDS.items():

    print(roi,coords)
# %%

out_type = "NIFTI_GZ"

mask_datasink = Node(DataSink(base_directory=MASK_RES_DEST),name="mask_datasink")

# infosource = Node(IdentityInterface(fields=["roi"]), name="infosource")
# infosource.iterables = [('roi', COORDS.keys())]

for roi in COORDS.keys():

    print(roi, COORDS[roi])
    
    make_sphere = Node(fsl.ImageMaths(),name="binary_sphere")
    make_sphere.inputs.in_file = MNI_SRC
    make_sphere.inputs.op_string = "-mul 0 -add 1 -roi {} 1 {} 1 {} 1 0 1".format(*COORDS[roi])
    print(make_sphere.inputs.op_string)

    expand_sphere = Node(fsl.ImageMaths(),name="expand_sphere")
    expand_sphere.inputs.op_string = "-kernel sphere 5 -fmean"

    binarize_sphere = Node(fsl.ImageMaths(),name="binarize_sphere")
    binarize_sphere.inputs.op_string = "-bin"

    rename_masks = Node(Rename(format_string = "{}_5mm_mask.nii.gz".format(roi)),name="rename_masks")

    make_mask_flow = Workflow(name="make_mask_flow",base_dir=MASK_RES_DEST)
    make_mask_flow.connect(make_sphere,"out_file",expand_sphere,"in_file")
    make_mask_flow.connect(expand_sphere,"out_file",binarize_sphere,"in_file")
    make_mask_flow.connect(binarize_sphere,"out_file",rename_masks,"in_file")
    make_mask_flow.connect(rename_masks,"out_file",mask_datasink,"masks")

    make_mask_flow.run()

# %%




