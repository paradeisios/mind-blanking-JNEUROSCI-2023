#%%

import sys 
sys.path.append("/home/boulakispar/Documents/GitLab/mb_activation/")


from utils.config import *
from utils.utils import *

from nipype import Node, Workflow, IdentityInterface,SelectFiles, DataSink
from nipype.interfaces import fsl
from nipype.algorithms import modelgen

#%%
contrast_list = list(range(1,19))


def sortcopes(copelist):
    return sorted(copelist)

def copelen(copelist):
    return len(copelist)

#%%
infosource = Node(IdentityInterface(fields=["contrast_list"]), name="infosource")
infosource.iterables = [('contrast_list', contrast_list)]

templates = {
                "copes"      : "*/fgls/*/cope{contrast_list}.nii.gz",
                "varcopes"   : "*/fgls/*/varcope{contrast_list}.nii.gz",
            }   

selectfiles = Node(SelectFiles(templates),name="selectfiles")
selectfiles.inputs.base_directory = MFX_DEST
#selectfiles.inputs.contrast_list = 1

copemerge = Node(fsl.Merge(),name="copemerge")
copemerge.inputs.dimension='t'

varcopemerge = Node(fsl.Merge(),name="varcopemerge")
varcopemerge.inputs.dimension='t'

l2model = Node(fsl.L2Model(), name='l2model')

flameo = Node(fsl.FLAMEO(),name="flameo")
flameo.inputs.run_mode = 'flame12'
flameo.inputs.mask_file = MNI_BRAIN_MASK_SRC

cluster = Node(fsl.Cluster(),name="cluster")
cluster.inputs.threshold = 2.3
cluster.inputs.out_threshold_file = True
cluster.inputs.out_localmax_txt_file  = True
cluster.inputs.out_index_file  = True

sink  = Node(DataSink(base_directory="/data/project/mb_resp/results_with_slice/fmri/mfx/fsl_mfx/second_level/"),name="sink")

# %%
mfx_flow = Workflow(name="mfx_flow",base_dir="/data/project/mb_resp/results_with_slice/fmri/mfx/fsl_mfx/second_level/")


mfx_flow.connect(infosource,"contrast_list",selectfiles,"contrast_list")

mfx_flow.connect(selectfiles,('copes', sortcopes),copemerge,"in_files")
mfx_flow.connect(selectfiles,('varcopes', sortcopes),varcopemerge,"in_files")

mfx_flow.connect(selectfiles,('copes', copelen),l2model,"num_copes")


mfx_flow.connect(copemerge,"merged_file",flameo,"cope_file")
mfx_flow.connect(varcopemerge,"merged_file",flameo,"var_cope_file")

mfx_flow.connect(l2model,"design_con",flameo,"t_con_file")
mfx_flow.connect(l2model,"design_grp",flameo,"cov_split_file")
mfx_flow.connect(l2model,"design_mat",flameo,"design_file")

mfx_flow.connect(flameo,"zstats",cluster,"in_file")

mfx_flow.connect(flameo,"copes",sink,"flameo.@copes")
mfx_flow.connect(flameo,"var_copes",sink,"flameo.@varcopes")
mfx_flow.connect(flameo,"zstats",sink,"flameo.@zstats")
mfx_flow.connect(flameo,"tstats",sink,"flameo.@tstats")

mfx_flow.connect(cluster,"threshold_file",sink,"cluster.@threshold_file")
mfx_flow.connect(cluster,"index_file",sink,"cluster.@index_file")
mfx_flow.connect(cluster,"localmax_txt_file",sink,"cluster.@localmax_txt_file")


mfx_flow.run(plugin='MultiProc', plugin_args={'n_procs' : nProccessors})
