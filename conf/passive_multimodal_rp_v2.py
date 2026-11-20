# task 8306

from Experiments.Passive import *
from core.Behavior import *
from Behaviors.HeadFixed import *
from Stimuli.Panda import *
from Stimuli.Tones_Panda import *
from Stimuli.Dot import *
from utils.helper_functions import *
from scipy import interpolate
import random
import pandas as pd
import os


# define session parameters
session_params = {
    'setup_conf_idx' : 0,
    'trial_selection': 'fixed',
    'max_res': 1000,
}

exp = Experiment()
exp.setup(logger, HeadFixed, session_params)



# ========================= Morph condition =========================
interp = lambda x: interpolate.splev(np.linspace(0, len(x), 100),
                            interpolate.splrep(np.linspace(0, len(x), len(x)), x)) if len(x) > 3 else x

morph_conditions = []

panda_obj = Tones_Panda()

block = exp.Block(
    difficulty=100, 
    next_up=100, 
    next_down=100, 
    staircase_window=20, 
    stair_up=0.75, 
    stair_down=0.55, 
    incremental_punishment=True
)

resp_obj = [315]      
rew_prob = [1]       
tone_pulse_freq = [0]
tone_volume = 15

rot_f = lambda: interp((np.random.rand(20)-.5) *100)
rots = rot_f() # rotation of the object 

for i in range(10):
    for idx, obj_comb in enumerate(resp_obj):
      morph_conditions += exp.make_conditions(stim_class=panda_obj, conditions={**block.dict(),                                               
          'obj_id'              : resp_obj[idx],
          'obj_dur'             : 9000,
          'obj_pos_x'           : 0,
          'obj_pos_y'           : 0.02,
          'obj_mag'             : 0.5,              # size of the object
          'obj_rot'             : (rots, rots),     # rotation of the object
          'obj_tilt'            : (0,0),            # tilt of the object
          'reward_port'         : rew_prob[idx], 
          'response_port'       : rew_prob[idx], 
          'reward_amount'       : 0,

          'tone_duration'       : 9000,
          'tone_frequency'      : 40500,
          'tone_volume'         : tone_volume,
          'tone_pulse_freq'     : [tone_pulse_freq[idx]]
          })



random.seed(0)
# random.shuffle(conditions)

conditions = morph_conditions

# run experiments
exp.push_conditions(conditions)
exp.start()






