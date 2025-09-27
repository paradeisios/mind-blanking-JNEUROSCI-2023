# %%

from utils.config import *
from utils.utils import *

import os
import sys
import numpy as np

from nipype.interfaces import matlab

from nipype import Node, Workflow, IdentityInterface, MapNode,SelectFiles, DataSink,Function
from nipype.interfaces import fsl, spm, matlab
from nipype.algorithms import rapidart, modelgen
from nipype.interfaces.base import Undefined
from nipype.interfaces.utility import Rename

from IPython.display import Image

# %%
out_type = "NIFTI"

fsl.FSLCommand.set_default_output_type(out_type)
matlab.MatlabCommand.set_default_paths(SPM_SRC)

# %%
# analysis varibles
exclude       = ["8437","8681","8680","8436","8761"]
subject_list  = [x[5:] for x in os.listdir(DATA_SRC) if x.startswith("sub")]
subject_list  = list(set(subject_list)^set(exclude))

nSubjects     = len(subject_list)
session       = "01"
TR            = 2.04
vol_removed   = 204
smooth_kernel = 6

# first level model variables

lasts = 5


cont1  = ('MB' , 'T', ['MB'],   [1])
cont2  = ('SDep','T', ['SDep'], [1])
cont3  = ('SInd','T', ['SInd'], [1])
cont4  = ('Sens','T', ['Sens'], [1])
cont5  = ('MB-SInd', 'T', ['MB','SInd'],[1,-1])
cont6  = ('MB-SDep', 'T', ['MB','SDep'],[1,-1])
cont7  = ('MB-Sens', 'T', ['MB','Sens'],[1,-1])

cont8   = ('MB-' , 'T', ['MB'],   [-1])
cont9   = ('SDep-','T', ['SDep'], [-1])
cont10  = ('SInd-','T', ['SInd'], [-1])
cont11  = ('Sens-','T', ['Sens'], [-1])
cont12  = ('SInd-MB', 'T', ['MB','SInd'],[-1,1])
cont13  = ('SDep-MB', 'T', ['MB','SDep'],[-1,1])
cont14  = ('Sens-MB', 'T', ['MB','Sens'],[-1,1])

cont15 = ("MB-Thinking","T",["MB","SInd","SDep"],[ 2,-1,-1])
cont16 = ("Thinking-MB","T",["MB","SInd","SDep"],[-2, 1, 1])

cont17 = ("Absence-Presence","T",["MB","SInd","SDep","Sens"],[ 3,-1,-1,-1])
cont18 = ("Presence-Absence","T",["MB","SInd","SDep","Sens"],[-3, 1, 1, 1])

contrasts = [cont1,cont2,cont3,cont4,cont5,cont6,cont7,cont8,\
             cont9,cont10,cont11,cont12,cont13,cont14,cont15,cont16,cont17,cont18]

# second level model variables
nContrasts           = len(contrasts)
contrast_list        = ["{:02d}".format(i) for i in range(1,nContrasts+1)]
group_level_contrast = ('Group', 'T', ['mean'], [1])

# %%
infosource = Node(IdentityInterface(fields=["subject_list"]), name="infosource")
infosource.iterables = [('subject_list', subject_list)]

templates = {"anat"      : "sub-s{subject_list}/ses-{session}/anat/sub-s{subject_list}_ses-{session}_T1w.nii.gz",
             "func"      : "sub-s{subject_list}/ses-{session}/func/sub-s{subject_list}_ses-{session}_task-ExpSamp_acq-{session}_run-{session}_bold.nii.gz",
             "triggers"  : "sub-s{subject_list}/ses-{session}/func/sub-s{subject_list}_ses-{session}_task-ExpSamp_acq-{session}_run-{session}_events.tsv"}

selectfiles = Node(SelectFiles(templates),name="selectfiles")
selectfiles.inputs.base_directory = DATA_SRC
selectfiles.inputs.session=session

# %%
#data storage
preproc_datasink      = Node(DataSink(base_directory=PREPROC_DEST),name="preproc_datasink")
first_level_datasink  = Node(DataSink(base_directory=FIRST_LEVEL_DEST),name="first_level_datasink")

# %%

# Brain Extraction 
bet = Node(fsl.BET(), name='bet')
bet.inputs.mask = True 
bet.inputs.frac = 0.3 

# Segmentation 
segment = Node(spm.Segment(), name='segment')
segment.inputs.gm_output_type = [True, True, True]
segment.inputs.wm_output_type = [True, True, True]
segment.inputs.csf_output_type = [True, True, True]
segment.inputs.save_bias_corrected = True
segment.inputs.clean_masks = 'light'
segment.inputs.gaussians_per_class = [1,1,2]
segment.inputs.affine_regularization = 'mni'
segment.inputs.bias_regularization = 0.001
segment.inputs.bias_fwhm = 60
segment.inputs.sampling_distance = 3 

# Normalization
normalize_struct = Node(spm.Normalize(),name="normalize_struct")
normalize_struct.inputs.template = MNI_BRAIN_SRC
normalize_struct.inputs.write_bounding_box = [[-np.inf, -np.inf, -np.inf], [np.inf, np.inf, np.inf]]

# Create Workflow
struct_flow = Workflow(name="struct_flow")

struct_flow.connect(bet,"out_file",segment,"data")
struct_flow.connect(segment,"bias_corrected_image",normalize_struct,"source")

struct_flow.write_graph(graph2use='flat', 
                        simple_form=True, 
                        dotfilename = os.path.join(PREPROC_DEST,"structual_pipeline.dot"))

Image(filename=os.path.join(PREPROC_DEST,"structual_pipeline.png"))

# %%

# Volume Removal
vol_removal = Node(fsl.ExtractROI(), name="vol_removal")
vol_removal.inputs.t_min = vol_removed 
vol_removal.inputs.t_size = -1 

# Realignment
realign = Node(spm.Realign(),name="realign")
realign.inputs.quality = 0.9
realign.inputs.fwhm = 5
realign.inputs.register_to_mean = True 
realign.inputs.interp = 2
realign.inputs.write_interp = 2
realign.inputs.write_mask = True 

# Artifact Detection
art = Node(rapidart.ArtifactDetect(), name="art")
art.inputs.parameter_source = 'SPM'
art.inputs.use_norm = Undefined
art.inputs.rotation_threshold = 0.05
art.inputs.translation_threshold = 3 
art.inputs.zintensity_threshold = 9
art.inputs.mask_type = 'spm_global'
art.inputs.save_plot = True 

# Slice Time Correction

slice_time = Node(fsl.SliceTimer(), name="slice_time")

# Coregistration
coregistration = Node(spm.Coregister(),name="coregistration")
coregistration.inputs.jobtype = 'estimate'
coregistration.inputs.cost_function = 'nmi'

# Normalization
normalize_func = Node(spm.Normalize(),name="normalize_func")
normalize_func.inputs.template = MNI_BRAIN_SRC
normalize_func.inputs.write_bounding_box = [[-np.inf, -np.inf, -np.inf], [np.inf, np.inf, np.inf]]

# Smoothing
smooth = Node(spm.Smooth(),name="smooth")
smooth.inputs.fwhm=[smooth_kernel,smooth_kernel,smooth_kernel]


# Create pipeline
func_flow = Workflow(name="func_flow")


func_flow.connect(vol_removal,"roi_file", slice_time, "in_file")

func_flow.connect(slice_time,"slice_time_corrected_file", realign, "in_files")

func_flow.connect(realign, "realigned_files", art, "realigned_files")
func_flow.connect(realign, "realignment_parameters", art, "realignment_parameters")

func_flow.connect(realign, "mean_image", coregistration, "source")


func_flow.connect(realign, "realigned_files", coregistration, "apply_to_files")


func_flow.connect(coregistration, "coregistered_files", normalize_func, "apply_to_files")
func_flow.connect(normalize_func, "normalized_files", smooth, "in_files")

func_flow.write_graph(graph2use='flat', 
                      simple_form=True, 
                      dotfilename=os.path.join(PREPROC_DEST,"functional_pipeline.dot"))

Image(filename=os.path.join(PREPROC_DEST,"functional_pipeline.png"))

# %%
#Resample grey matter to functional size
resample_gm = Node(fsl.FLIRT(),name="resample_gm")

#Threshold grey matter
thresh_gm = Node(fsl.ImageMaths(),name="thresh_gm")
thresh_gm.inputs.op_string = "-thr .2"

#Binarize grey matter
binary_gm = Node(fsl.ImageMaths(),name="binary_gm")
binary_gm.inputs.op_string = "-bin"

#Mask image with grey matter mask
mask_func = Node(fsl.ApplyMask(),name="mask_func")

mask_flow = Workflow(name="mask_flow")
mask_flow.connect(resample_gm,"out_file",thresh_gm,"in_file")
mask_flow.connect(thresh_gm,"out_file",binary_gm,"in_file")
#mask_flow.connect(binary_gm,"out_file",mask_func,"mask_file")

mask_flow.write_graph(graph2use='flat', 
                      simple_form=True, 
                      dotfilename=os.path.join(PREPROC_DEST,"mask_pipeline.dot"))

Image(filename=os.path.join(PREPROC_DEST,"mask_pipeline.png"))

# %%

#create connections between functional and anatomical

preprocess_flow = Workflow(name="preprocess",base_dir=PREPROC_DEST)

preprocess_flow.connect([

                 (struct_flow,func_flow,[("segment.bias_corrected_image","coregistration.target")]),
                 (struct_flow,func_flow,[("segment.bias_corrected_image","normalize_func.source")]),
                 (struct_flow,mask_flow,[("segment.normalized_gm_image","resample_gm.in_file")]),
                 (func_flow,mask_flow,[("normalize_func.normalized_files","resample_gm.reference")]),
                # (func_flow,mask_flow,[("smooth.smoothed_files","mask_func.in_file")])

                  ])

preprocess_flow.write_graph(graph2use='colored', 
                       simple_form=True, 
                       dotfilename=os.path.join(PREPROC_DEST,"preprocessing_pipeline.dot"))

preprocess_flow.write_graph(graph2use='flat', 
                       simple_form=True, 
                       dotfilename=os.path.join(PREPROC_DEST,"preprocessing_pipeline_flat.dot"))

Image(filename=os.path.join(PREPROC_DEST,"preprocessing_pipeline.png"))

# %%
getsubjectinfo = Node(Function(input_names=["fname","TR","lasts","scans_removed"],
                              output_names=['subject_info'],
                              function=gather_subject_info),
                              name='getsubjectinfo')

getsubjectinfo.inputs.lasts = lasts
getsubjectinfo.inputs.TR = TR
getsubjectinfo.inputs.scans_removed = vol_removed

specifymodel = Node(modelgen.SpecifySPMModel(),name="specifymodel")
specifymodel.inputs.concatenate_runs = False
specifymodel.inputs.input_units = "scans"
specifymodel.inputs.output_units = "scans"
specifymodel.inputs.time_repetition = TR
specifymodel.inputs.high_pass_filter_cutoff = 128
specifymodel.inputs.parameter_source = "SPM"

level1design = Node(spm.Level1Design(),name="level1design")
level1design.inputs.bases = {'hrf': {'derivs': [0, 0]}}
level1design.inputs.timing_units = "scans"
level1design.inputs.interscan_interval = TR
level1design.inputs.model_serial_correlations = "AR(1)"

level1estimate = Node(spm.EstimateModel(),name="level1estimate")
level1estimate.inputs.estimation_method = {'Classical': 1}
level1estimate.inputs.write_residuals = False

conestimate = Node(spm.EstimateContrast(), name="conestimate")
conestimate.inputs.contrasts = contrasts

first_level_flow = Workflow(name="first_level_flow",base_dir=FIRST_LEVEL_DEST)

first_level_flow.connect(getsubjectinfo,"subject_info",specifymodel,"subject_info")
first_level_flow.connect(specifymodel,"session_info",level1design,"session_info")
first_level_flow.connect(level1design,"spm_mat_file",level1estimate,"spm_mat_file")

first_level_flow.connect(level1estimate,"spm_mat_file",conestimate,"spm_mat_file")
first_level_flow.connect(level1estimate,"beta_images",conestimate,"beta_images")
first_level_flow.connect(level1estimate,"residual_image",conestimate,"residual_image")

first_level_flow.write_graph(graph2use='flat', 
                             simple_form=True, 
                             dotfilename=os.path.join(FIRST_LEVEL_DEST,"first_level_pipeline.dot"))

Image(filename=os.path.join(FIRST_LEVEL_DEST,"first_level_pipeline.png"))

# %%

analysis = Workflow(name="analysis",base_dir=FMRI_RES_DEST)

analysis.connect([
                     (infosource,selectfiles,[("subject_list","subject_list")]),
                     (infosource,preproc_datasink,[("subject_list","container")]),
                     (selectfiles,preprocess_flow,[("anat","struct_flow.bet.in_file")]),
                     (selectfiles,preprocess_flow,[("func","func_flow.vol_removal.in_file")]),
                     (selectfiles,first_level_flow,[("triggers","getsubjectinfo.fname")]),
                     (preprocess_flow,first_level_flow,[("func_flow.smooth.smoothed_files","specifymodel.functional_runs")]),
                     (preprocess_flow,first_level_flow,[("func_flow.realign.realignment_parameters","specifymodel.realignment_parameters")]),
                     (preprocess_flow,first_level_flow,[("func_flow.art.outlier_files","specifymodel.outlier_files")]),
                  ])



analysis.connect([
                     (selectfiles,preproc_datasink,[("triggers","triggers.@triggers")]),
                     
                    # (preprocess_flow,preproc_datasink,[("struct_flow.bet.mask_file","bet.@bet_mask")]),
#                      (preprocess_flow,preproc_datasink,[("struct_flow.segment.bias_corrected_image","segment.@bias_corrected_image")]),
                     (preprocess_flow,preproc_datasink,[("struct_flow.segment.native_gm_image","segment.@native_gm_image")]),
                     (preprocess_flow,preproc_datasink,[("struct_flow.segment.normalized_gm_image","segment.@normalized_gm_image")]),
                     (preprocess_flow,preproc_datasink,[("struct_flow.segment.modulated_gm_image","segment.@modulated_gm_image")]),
                     
                     (preprocess_flow,preproc_datasink,[("struct_flow.normalize_struct.normalized_files","normalize_struct.@normalized")]),
#                      (preprocess_flow,preproc_datasink,[("struct_flow.binarize_gm.out_file","masks.@subject_space")]),
#                      (preprocess_flow,preproc_datasink,[("struct_flow.normalize_gm.normalized_source","masks.@mni_space")]),
            
#                      (preprocess_flow,preproc_datasink,[("func_flow.realign.realigned_files","realign.@realigned_image")]),
                     (preprocess_flow,preproc_datasink,[("func_flow.realign.realignment_parameters","realign.@parameters")]),
                     (preprocess_flow,preproc_datasink,[("func_flow.art.outlier_files","art.@art_outliers")]),
                     (preprocess_flow,preproc_datasink,[("func_flow.art.plot_files","art.@plot_files")]),
#                      (preprocess_flow,preproc_datasink,[("func_flow.coregistration.coregistered_files","coregistration.@coregistered")]),
#                      (preprocess_flow,preproc_datasink,[("func_flow.normalize_func.normalized_files","normalize_func.@normalized")]),
                     (preprocess_flow,preproc_datasink,[("func_flow.smooth.smoothed_files","smooth.@smoothed_image")]),
    
                     #(first_level_flow,first_level_datasink,[("level1estimate.spm_mat_file","results.@design_matrix")]),
                     (first_level_flow,first_level_datasink,[("conestimate.con_images","results.@con_images")]),
                     (first_level_flow,first_level_datasink,[("conestimate.spmT_images","results.@spmT_images")]),
                     (first_level_flow,first_level_datasink,[("conestimate.spm_mat_file","results.@spm_mat_file")]),

                  ])

analysis.write_graph(graph2use='colored', simple_form=True, dotfilename=os.path.join(FMRI_RES_DEST,"pipeline.dot"))
analysis.write_graph(graph2use='flat', simple_form=True, dotfilename=os.path.join(FMRI_RES_DEST,"pipeline_flat.dot"))

Image(filename=os.path.join(FMRI_RES_DEST,"pipeline.png"))

# %%

analysis.run(plugin='MultiProc', plugin_args={'n_procs' : nProccessors})


# %%
infosource = Node(IdentityInterface(fields=["contrast_list"]), name="infosource")
infosource.iterables = [("contrast_list", contrast_list)]

templates = {"con": "results/*/con_00{contrast_list}.nii"}
selectfiles = Node(SelectFiles(templates),name="selectfiles")
selectfiles.inputs.base_directory = FIRST_LEVEL_DEST

second_level_datasink = Node(DataSink(base_directory=SECOND_LEVEL_DEST),name="datasink")

# %%

onesamplettestdes = Node(spm.OneSampleTTestDesign(),name="onesampttestdes")

level2estimate = Node(spm.EstimateModel(estimation_method={'Classical': 1}),name="level2estimate")

level2conestimate = Node(spm.EstimateContrast(group_contrast=True),name="level2conestimate")
level2conestimate.inputs.contrasts = [group_level_contrast]

mask_second_level = Node(fsl.ApplyMask(),name="mask_second_level")
mask_second_level.inputs.mask_file = MNI_BRAIN_MASK_SRC

rename_maps = Node(Rename(format_string = "%(new_name)s_T_img.nii"),name="rename_maps")

renameDir =  Node(Function(input_names=["x","contrasts"],
                              output_names=['new_name'],
                              function=rename_cons),
                              name='renameDir')
renameDir.inputs.contrasts = contrasts

# %%
group_level_analysis = Workflow(name="group_level_spm",base_dir=SECOND_LEVEL_DEST)

group_level_analysis.connect(infosource, "contrast_list", selectfiles, "contrast_list")
group_level_analysis.connect(infosource, "contrast_list", renameDir, "x")
group_level_analysis.connect(renameDir, "new_name", second_level_datasink, "container")
group_level_analysis.connect(renameDir, "new_name", rename_maps, "new_name")

group_level_analysis.connect(selectfiles,"con",onesamplettestdes,"in_files")
group_level_analysis.connect(onesamplettestdes,"spm_mat_file",level2estimate,"spm_mat_file")
group_level_analysis.connect(level2estimate,"spm_mat_file",level2conestimate,"spm_mat_file")
group_level_analysis.connect(level2estimate,"beta_images",level2conestimate,"beta_images")
group_level_analysis.connect(level2estimate,"residual_image",level2conestimate,"residual_image")

group_level_analysis.connect(level2conestimate,"spmT_images",mask_second_level,"in_file")
group_level_analysis.connect(mask_second_level,"out_file",rename_maps,"in_file")

group_level_analysis.connect(level2conestimate,"spm_mat_file",second_level_datasink,"group_level.@spm_mat_file")
group_level_analysis.connect(rename_maps,"out_file",second_level_datasink,"group_level.@spmT_images_masked")
group_level_analysis.connect(level2conestimate,"spmT_images",second_level_datasink,"group_level.@spmT_images")
group_level_analysis.connect(level2conestimate,"con_images",second_level_datasink,"group_level.@con_images")

group_level_analysis.write_graph(graph2use='flat', 
                                 simple_form=True, 
                                 dotfilename=os.path.join(SECOND_LEVEL_DEST,"second_level_pipeline.dot"))

Image(filename=os.path.join(SECOND_LEVEL_DEST,"second_level_pipeline.png"))

# %%
group_level_analysis.run(plugin='MultiProc', plugin_args={'n_procs' : nProccessors})
