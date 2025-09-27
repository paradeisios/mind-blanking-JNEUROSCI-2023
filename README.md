**Note:** The raw data of this project can be found [here](https://openneuro.org/datasets/ds004134/versions/1.0.0) in BIDS format. But the codes are not compatible with the BIDS format. To run the codes, it is recommended to download the organized files from [here](https://osf.io/download/g57ve/). 

# Introduction 

Mind-blanking (MB) is the impression of having no thought, a brief moment in our mental life where weare unable to recover any mental content. Previous research has examined the neural correlates of top-down, evoked MB, as people tried to empty their thoughts. Here, we examine how MB occurs spontaneuously during ongoing mentation, as people are left to let their minds wander. For this purpose, we used fMRI-based experience-sampling data in typical healthy individuals [(Van Calster et al, 2017)](https://doi.org/10.1162/jocn_a_01025) in order to:

1. examine whole-brain correlaes of spontaneuous MB occurences
2. determine whether previously reported MB correlates in self-induced MB match those of spontaneuous MB.

# Methods

Mind-blanking (MB) is the instantaneous impression of having no reportable mental content during ongoing thinking, challenging
the view of a constantly thought-oriented brain during wakefulness. Given that MB is only partially deciphered, we aimed at
characterizing its neurobehavioral profile. For this purpose, we used fMRI-based experience-sampling data in typical healthy 
individuals [(Van Calster et al, 2017)](https://doi.org/10.1162/jocn_a_01025) in order to: 

1. account for the behavioral quantification of spontaneous (no induction) MB occurrences
2. determine MB’s inter-state dynamics
3. estimate the MB’s functional connectome at the whole-brain level.

Data were acquired from 36 typical participants (27 females, 9 males, mean age: 23y±2.9) within a 3T MRI scanner while they
were at rest with eyes open. Randomly presented auditory sounds (n=50) prompted the participants to evaluate and chose by
button press the mental content in which they were prior the probe. Possible mental states were: 
- MB 
- Perception of sensory stimuli without internal thoughts (Sens) 
- Stimulus-dependent thoughts (SDep) 
- stimulus-independent thoughts (SInd) 

For our analysis, we only used participants with at least one of each response available in their dataset (n=31). This repository contains all the codes for preprocessing and analysis of this dataset.

# fMRI activation analysis

To examine brain regions associated with MB, we introduced mental states as events in an fMRI GLM, and examined activity across participants in the group level. To examine differences between MB and the rest of the mental states, we performed contrast analysis on the individual mental state regressors.

# ROI analysis 

Based on our a-priori assumptions about the role of frontal regions in attentional resource control and maintaining supervision of our stream of consciousness, we performed a Bayesian linear modelling, using an N(0,1) conservative prior to model beta parameters as a function of the mental states. Replication analysis included lax and stricter priors, as well as uninformative. 

# How to Execute Codes


**pulling the code**

```
cd /path/to/code_directory
git clone https://gitlab.uliege.be/Paradeisios.Boulakis/mb_activation.git
cd mb_activation
```

**fmri analysis**

Please note that in order to run to run this analysis, you should have a functioning FSL and SPM installation.

Please go to utils/config.py and change the input/output folders to match local in your computer.

```
conda env create -f environment.yml
conda activate fmri_env
bash run_full_fmri_analysis.sh
```

**bayesian analysis**

```
conda create -c conda-forge -n pymc3_env pymc3 theano-pymc mkl mkl-service seaborn jupyterlab
conda activate pymc3_env
```

**interactive plots**

To examine the uncorrected maps, please clone the repository locally and open the .html files in your browser.

**Important**
The plots are modified to facilitate visualization, such as post-hoc increases in text size.

# How to cite
To cite the repository, please use the following DOI : 10.5281/zenodo.8302116.
