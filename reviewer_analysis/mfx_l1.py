#%%
import sys 
sys.path.append("/home/boulakispar/Documents/GitLab/mb_activation/")


from utils.config import *
from utils.utils import *

from nipype import Node, Workflow, IdentityInterface, MapNode,SelectFiles, DataSink,Function
from nipype.interfaces import fsl
from nipype.algorithms import modelgen

# %%

subject_list = [x for x in os.listdir(PREPROC_DEST) if x.startswith("8")]


TR            = 2.04
vol_removed   = 204
lasts         = 5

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


# %%

infosource = Node(IdentityInterface(fields=["subject_list"]), name="infosource")
infosource.iterables = [('subject_list', subject_list)]

templates = {
                "func"      : "{subject_list}/smooth/*/*.nii",
                "params"    : "{subject_list}/realign/*/*.txt",
                "outliers"  : "{subject_list}/art/*/*.txt",
                "triggers"  : "{subject_list}/triggers/*.tsv"
            }   

selectfiles = Node(SelectFiles(templates),name="selectfiles")
selectfiles.inputs.base_directory = PREPROC_DEST


getsubjectinfo = Node(Function(input_names=["fname","TR","lasts","scans_removed"],
                              output_names=['subject_info'],
                              function=gather_subject_info),
                              name='getsubjectinfo')

getsubjectinfo.inputs.lasts = lasts
getsubjectinfo.inputs.TR = TR
getsubjectinfo.inputs.scans_removed = vol_removed

specifymodel = Node(modelgen.SpecifyModel(),name="specifymodel")
specifymodel.inputs.input_units = "scans"
specifymodel.inputs.time_repetition = TR
specifymodel.inputs.high_pass_filter_cutoff = 128
specifymodel.inputs.parameter_source = "SPM"


level1design = Node(fsl.Level1Design(),name="level1design")
level1design.inputs.interscan_interval = TR
level1design.inputs.bases = {'dgamma':{'derivs': False}}
level1design.inputs.model_serial_correlations=True
level1design.inputs.contrasts=contrasts

featmodel = Node(fsl.FEATModel(),name="featmodel")

fgls = Node(fsl.FILMGLS(),name="fgls")
fgls.inputs.smooth_autocorr = True



sink  = Node(DataSink(base_directory="/data/project/mb_resp/results_with_slice/fmri/mfx/fsl_mfx/first_level/"),name="sink")

# %%
ffx_flow = Workflow(name="ffx_flow",base_dir="/data/project/mb_resp/results_with_slice/fmri/mfx/fsl_mfx/first_level/")


ffx_flow.connect(infosource,"subject_list",selectfiles,"subject_list")

ffx_flow.connect(selectfiles,"triggers", getsubjectinfo,"fname")
ffx_flow.connect(selectfiles,"func", specifymodel,"functional_runs") 
ffx_flow.connect(selectfiles,"outliers", specifymodel,"outlier_files")
ffx_flow.connect(selectfiles,"params", specifymodel,"realignment_parameters")
ffx_flow.connect(getsubjectinfo,"subject_info", specifymodel,"subject_info")
ffx_flow.connect(specifymodel,"session_info",level1design,"session_info")

ffx_flow.connect(level1design,"fsf_files",featmodel,"fsf_file")
ffx_flow.connect(level1design,"ev_files",featmodel,"ev_files")

ffx_flow.connect(selectfiles,"func",fgls,"in_file")
ffx_flow.connect(featmodel,"design_file",fgls,"design_file")
ffx_flow.connect(featmodel,"con_file",fgls,"tcon_file")



ffx_flow.connect(level1design,"fsf_files",sink,"design.@fsf")

ffx_flow.connect(featmodel,"design_image",sink,"model.@desmat")
ffx_flow.connect(featmodel,"design_file",sink,"model.@design")

ffx_flow.connect(fgls,"zstats",sink,"film.@zstats")
ffx_flow.connect(fgls,"copes",sink,"film.@copes")
ffx_flow.connect(fgls,"varcopes",sink,"film.@varcopes")
ffx_flow.connect(fgls,"param_estimates",sink,"film.@param_estimates")
ffx_flow.connect(fgls,"dof_file",sink,"film.@dof_file")


ffx_flow.run(plugin='MultiProc', plugin_args={'n_procs' : nProccessors})

# %%
contrast_list = list(range(1,19))

infosource = Node(IdentityInterface(fields=["contrast_list"]), name="infosource")
infosource.iterables = [('contrast_list', contrast_list)]
# %%
