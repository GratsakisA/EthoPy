# Object experiment task 569
from Experiments.Passive import *
from Behaviors.HeadFixed import *
from Stimuli.Tones_Panda import TonesPanda
from scipy import interpolate
import time
import random
import numpy as np
from datetime import datetime
from collections import Counter

interp = lambda x: interpolate.splev(np.linspace(0, len(x), 100),
                            interpolate.splrep(np.linspace(0, len(x), len(x)), x)) if len(x) > 3 else x


# define session parameters
session_params = {
    'setup_conf_idx'        : 0,
    'max_res': 1000,
}

exp = Experiment()
exp.setup(logger, HeadFixed, session_params)



conditions = []

# define environment conditions
env_key = {
    # Experimental parameters
    'abort_duration'        : 0,
    'punish_duration'       : 10000,
    'init_ready'            : 50,
    'trial_ready'           : 150,
    'intertrial_duration'   : 500,
    'trial_duration'        : 1,
    'reward_duration'       : 5000
    }

print(env_key)

panda_obj = TonesPanda()
panda_obj.fill_colors.set({'background' : (0, 0, 0),
                           'start'      : (0.2, 0.2, 0.2),
                           'reward'     : (0.6, 0.6, 0.6),
                           'punish'     : (0, 0, 0)})



# Difficulty 2 , 

resp_obj = [218,219,212,213]      
rew_prob = [1,1,2,2]       
tone_pulse_freq = [0,0,100,100]     

rot_f = lambda: interp((np.random.rand(20)-.5) *100)
rots = rot_f() # rotation of the object 

block = exp.Block(difficulty=2, 
                  next_up=2, 
                  next_down=2, 
                  staircase_window=30,
                  trial_selection='fixed', 
                  stair_up=0.75, 
                  stair_down=0.55, 
                  # incremental_punishment=True
                 ) 


# ============================== multimodal condition ==============================

multi_cond = []

resp_obj = [218,219,212,213]      
rew_prob = [1,1,2,2]       
tone_pulse_freq = [0,0,100,100]     

rot_f = lambda: interp((np.random.rand(20)-.5) *100)
rots = rot_f() # rotation of the object 


for idx, obj_comb in enumerate(resp_obj):
    multi_cond += exp.make_conditions(stim_class=panda_obj, conditions={**env_key, **block.dict(),
          'obj_id'              : resp_obj[idx],
          'obj_dur'             : 9000,
          'obj_pos_x'           : 0, 
          'obj_pos_y'           : 0.02, 
          'obj_mag'             : 0.5,              # size of the object
          'obj_rot'             : (rots, rots),     # rotation of the object
          'obj_tilt'            : (0,0),            # tilt of the object
          'reward_port'         : rew_prob[idx], 
          'response_port'       : rew_prob[idx], 
          'reward_amount'       : 8,
          'condition_type': 'multimodal',

          'tone_duration'       : 9000,
          'tone_frequency'      : 40500,
          'tone_volume'         : 20,
          'tone_pulse_freq'     : [tone_pulse_freq[idx]]
          })

print(f'number of multimodal trials: {len(multi_cond)}')

# ============================== visual condition ==============================

visual_cond = []

resp_obj = [218,219,212,213]      
rew_prob = [1,1,2,2]       
tone_pulse_freq = [0,0,100,100]     

rot_f = lambda: interp((np.random.rand(20)-.5) *100)
rots = rot_f() # rotation of the object 

for idx, obj_comb in enumerate(resp_obj):
    visual_cond += exp.make_conditions(stim_class=panda_obj, conditions={**env_key, **block.dict(),
          'obj_id'              : resp_obj[idx],
          'obj_dur'             : 9000,
          'obj_pos_x'           : 0, 
          'obj_pos_y'           : 0.02, 
          'obj_mag'             : 0.5,              # size of the object
          'obj_rot'             : (rots, rots),     # rotation of the object
          'obj_tilt'            : (0,0),            # tilt of the object
          'reward_port'         : rew_prob[idx], 
          'response_port'       : rew_prob[idx], 
          'reward_amount'       : 8,
          'condition_type': 'visual',

          'tone_duration'       : 9000,
          'tone_frequency'      : 40500,
          'tone_volume'         : 0,
          'tone_pulse_freq'     : [tone_pulse_freq[idx]]
          })

print(f'number of visual trials: {len(visual_cond)}')

# ============================== auditory condition ==============================

auditory_cond = []

resp_obj = [218,219,212,213]      
rew_prob = [1,1,2,2]       
tone_pulse_freq = [0,0,100,100]     

rot_f = lambda: interp((np.random.rand(20)-.5) *100)
rots = rot_f() # rotation of the object 

for idx, obj_comb in enumerate(resp_obj):
    auditory_cond += exp.make_conditions(stim_class=panda_obj, conditions={**env_key, **block.dict(),
          'obj_id'              : resp_obj[idx],
          'obj_dur'             : 9000,
          'obj_pos_x'           : 0, 
          'obj_pos_y'           : 0.02, 
          'obj_mag'             : 0,      # <--------------- mag = 0 
          'obj_rot'             : (rots, rots),     # rotation of the object
          'obj_tilt'            : (0,0),            # tilt of the object
          'reward_port'         : rew_prob[idx], 
          'response_port'       : rew_prob[idx], 
          'reward_amount'       : 8,
          'condition_type': 'auditory',

          'tone_duration'       : 9000,
          'tone_frequency'      : 40500,
          'tone_volume'         : 20,
          'tone_pulse_freq'     : [tone_pulse_freq[idx]]
          })

print(f'number of auditory trials: {len(auditory_cond)}')
# ============================== multimodal 50-50 condition ==============================

multi50_cond = []

resp_obj = [215,215]      
rew_prob = [0,0]       
tone_pulse_freq = [0,100]     

rot_f = lambda: interp((np.random.rand(20)-.5) *100)
rots = rot_f() # rotation of the object 


for idx, obj_comb in enumerate(resp_obj):
    multi50_cond += exp.make_conditions(stim_class=panda_obj, conditions={**env_key, **block.dict(),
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
          'condition_type': 'multi50',

          'tone_duration'       : 9000,
          'tone_frequency'      : 40500,
          'tone_volume'         : 0,
          'tone_pulse_freq'     : [tone_pulse_freq[idx]]
          })

print(f'number of multimodal 50-50 trials: {len(multi50_cond)}')

# ============================== visual 50-50 condition ==============================

visual50_cond = []

resp_obj = [215]      
rew_prob = [0]       
tone_pulse_freq = [0]     

rot_f = lambda: interp((np.random.rand(20)-.5) *100)
rots = rot_f() # rotation of the object 


for idx, obj_comb in enumerate(resp_obj):
    visual50_cond += exp.make_conditions(stim_class=panda_obj, conditions={**env_key, **block.dict(),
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
          'condition_type': 'visual50',

          'tone_duration'       : 9000,
          'tone_frequency'      : 40500,
          'tone_volume'         : 20,
          'tone_pulse_freq'     : [tone_pulse_freq[idx]]
          })

print(f'number of visual50_cond trials: {len(visual50_cond)}')

# shuffle conditions
# all_conditions = multi_cond * 2  + multi50_cond + visual_cond * 2  + visual50_cond + auditory_cond 

all_conditions = multi_cond * 4 + visual_cond + visual_cond + visual_cond + auditory_cond + auditory_cond + auditory_cond + multi50_cond + visual50_cond



print(f'total number of total conditions {len(all_conditions)}')


# # seed_value = int(datetime.now().strftime("%Y%m%d"))
# seed_value = int(datetime.now().timestamp()) % (2**32)
# np.random.seed(seed_value)
# random.shuffle(all_conditions)


while len(all_conditions) < 300:
    all_conditions += all_conditions

random.shuffle(all_conditions)
conditions = all_conditions[:300]


counts = Counter([c['condition_type'] for c in conditions])

print("Condition breakdown in 300 trials:")
for k, v in counts.items():
    print(k, v)
# for i, c in enumerate(conditions):
#     print(i, c['condition_type'], c['obj_id'])


# run experiments
exp.push_conditions(conditions)
exp.start()