import os

WORK_DIR = "/data/project/mb_resp"              # main working folder, everything will be done here
DATA_SRC = os.path.join(WORK_DIR,"dataset")     # dataset folder, where data will be downloaded from openneuro
RES_DEST = os.path.join(WORK_DIR,"results_with_slice")     # results folder, where all analysis will be saved

FMRI_RES_DEST     = os.path.join(RES_DEST,"fmri")               # fmri folder for univariate analysis
PREPROC_DEST      = os.path.join(FMRI_RES_DEST,"preprocess")    # preproccesing logs
FIRST_LEVEL_DEST  = os.path.join(FMRI_RES_DEST,"firstLevel")    # first level logs
SECOND_LEVEL_DEST = os.path.join(FMRI_RES_DEST,"secondLevel")   # second level logs and group level analysis
MASK_RES_DEST     = os.path.join(RES_DEST,"fmri_masks")    # masks for ROI analysis
MFX_DEST          = os.path.join(FMRI_RES_DEST,"mfx","fsl_mfx","first_level","ffx_flow")    # masks for ROI analysis
MFX_RES           = os.path.join(FMRI_RES_DEST,"mfx","fsl_mfx","second_level","flameo")

BEHAV_RES_DEST    = os.path.join(RES_DEST,"behavioral")         # behavioral dataset with extracted timeseries

SPM_SRC  = "/home/boulakispar/dev/tbox/matlab/spm12/"           # local path to SPM
FSL_SRC  = "/home/boulakispar/dev/tbox/fsl/"                    # local path to FSL

MNI_SRC            = os.path.join(FSL_SRC,"data","standard","MNI152_T1_2mm.nii")            # local path to MNI templates
MNI_BRAIN_SRC      = os.path.join(FSL_SRC,"data","standard","MNI152_T1_2mm_brain.nii")      # local path to MNI templates
MNI_BRAIN_MASK_SRC = os.path.join(FSL_SRC,"data","standard","MNI152_T1_2mm_brain_mask.nii") # local path to MNI templates


# Here we define some variables that remain constant across the analysis. Please change to faciliate computer perfomance and reanalysis purposes.

nProccessors =  8

COORDS = {
            "ACC" : [43, 82, 33], #in voxel space, conversion of FSLEyes
            "LHP" : [58, 46, 34], #in voxel space, conversion of FSLEyes
            "BRC" : [68, 76, 46]  #in voxel space, conversion of FSLEyes
        }

ONLINE_CODE = "ds004134"
