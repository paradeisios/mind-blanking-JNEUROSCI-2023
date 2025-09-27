def gather_subject_info(fname,TR,lasts,scans_removed):
    
 
    import pandas as pd
    import numpy as np
    from nipype.interfaces.base import Bunch
    
    df = pd.read_csv(fname,sep="\t")   
    
    df = df.loc[df.state!="Err "]
    df["onset"] = np.round(df["onset"]).astype(int)
   
    onset_offset = 5 - lasts - (scans_removed-200)
    
    
    conditions = []
    onsets     = []
    durations  = []
    
    for state in df.groupby(["state"]):
        
        conditions.append(state[0][0].replace(" ",""))
        onsets.append(state[1].onset + onset_offset)
        durations.append([lasts for x in state[1].onset])

    subject_info = Bunch(conditions=conditions,
                          onsets=onsets,
                          durations=durations)
    
    return subject_info


def slice_time_info(func,TR):
    
    import nibabel as nib
    
    img = nib.load(func)
    
    num_slices        = img.header.get_data_shape()[-1]
    slice_order       = list(range(1,num_slices+1))
    time_acquisition  = TR-(TR/num_slices)
    
    return num_slices,slice_order,time_acquisition


def rename_cons(x,contrasts):
    
    return contrasts[int(x)-1][0]

def gather_segmentation(gm,wm,csf):
    return[gm,wm,csf]
