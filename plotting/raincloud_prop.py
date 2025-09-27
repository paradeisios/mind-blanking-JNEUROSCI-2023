# %%
import ptitprince as pt
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

plt.style.use('dark_background')

# %%

df = pd.read_csv('/home/boulakispar/Desktop/prop.csv')
# %%
f,a = plt.subplots(figsize=(6,4))
pt.RainCloud(x = "state", 
             y = "prop", 
             data = df,
             order=['MB',"SDep","SInd","Sens"],
             width_viol = .5,
             bw=.4,
             move=.2)
a.set_yticks(np.arange(0,.9,.2))
a.set_ylabel("Proportion of Responses",fontsize=18)
a.set_xlabel(" ")
a.tick_params(axis='both', which='major', labelsize=18)


plt.tight_layout()

# %%
