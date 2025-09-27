from utils.config import DATA_SRC,ONLINE_CODE
import openneuro
import os

if not os.path.exists(DATA_SRC):
    os.makedirs(DATA_SRC) 


openneuro.download(dataset=ONLINE_CODE,target_dir=DATA_SRC)
