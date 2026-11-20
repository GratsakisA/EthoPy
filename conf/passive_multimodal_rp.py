# task 8306

from Experiments.Passive import *
from core.Behavior import *
from Behaviors.HeadFixed import HeadFixed
from Stimuli.Panda import Panda
from Stimuli.Dot import Dot
from utils.helper_functions import *
from scipy import interpolate
import random
import numpy as np

# define session parameters
session_params = {
    'setup_conf_idx' : 0,
    'trial_selection': 'fixed',
    'max_res': 1000,
}

exp = Experiment()
exp.setup(logger, HeadFixed, session_params)

# # ========================= Dot condition =========================

# # define stimulus conditions
# key = {
#     'bg_level'              : [[1, 1, 1]],
#     'dot_level'             : [[0, 0, 0]],
#     'dot_x'                 : list(np.array(range(-450, 451, 75))/1000),
#     'dot_y'                 : list(np.array(range(-300, 301, 75))/1000),
#     'dot_xsize'             : .075,
#     'dot_ysize'             : .075,
#     'dot_shape'             : 'rect',
#     'dot_time'              : .25,
# }

# repeat_n = 10 #### make sure to change back to 10!!!

# dot_conditions = []
# dot = Dot()
# dot.photodiode = False
# dot.rec_fliptimes = False
# block = exp.Block(
#     difficulty=1, 
#     next_up=1, 
#     next_down=1, 
#     trial_selection='fixed', 
#     metric='dprime', 
#     stair_up=1, 
#     stair_down=0.5
# )

# for rep in range(0, repeat_n):
#     dot_conditions += exp.make_conditions(
#         stim_class=dot,  
#         conditions={**block.dict(), **key}
#     )
    
# random.seed(0)
# random.shuffle(dot_conditions) # randomize conditions


interp = lambda x: interpolate.splev(np.linspace(0, len(x), 100),
                            interpolate.splrep(np.linspace(0, len(x), len(x)), x)) if len(x) > 3 else x

panda_obj = Panda()

block = exp.Block(
    difficulty=100, 
    next_up=100, 
    next_down=100, 
    staircase_window=20, 
    stair_up=0.75, 
    stair_down=0.55, 
)

trial_duration = 3000
rand_n = 7 ## relative to the trial_duration to adjut speed, modify the number inside the np.random.rand(); 20 works fro obj_dur 9000, 11 for 5000
repetitions = 5

random.seed(0)
rot_f = lambda: interp((np.random.rand(rand_n)-.5) *100) 
rots = rot_f() # rotation of the object


### multimodal ###

multi_conditions = []

resp_obj = [419,418,417,416,415,415,414,413,412,411]      
tone_pulse_freq = [0,0,0,0,0,100,100,100,100,100]
tone_volume = 15

for i in range(repetitions):
    for idx, the_obj in enumerate(resp_obj):
        multi_conditions += exp.make_conditions(stim_class=panda_obj, conditions={**block.dict(),                                               
          'obj_id'              : the_obj,
          'obj_dur'             : trial_duration,
          'obj_pos_x'           : 0,
          'obj_pos_y'           : 0.02,
          'obj_mag'             : 0.5,              # size of the object
          'obj_rot'             : [[rots]],     # rotation of the object
          'tone_duration'       : trial_duration,
          'tone_frequency'      : 40500,
          'tone_volume'         : tone_volume,
          'tone_pulse_freq'     : [tone_pulse_freq[idx]]
          })
print(f'number of multimodal trials: {len(multi_conditions)}')


### visual conditions
visual_conditions = []

resp_obj = [419,418,417,416,415,414,413,412,411]      

for i in range(repetitions):
    for idx, the_obj in enumerate(resp_obj):
        visual_conditions += exp.make_conditions(stim_class=panda_obj, conditions={**block.dict(),                                               
          'obj_id'              : the_obj,
          'obj_dur'             : trial_duration,
          'obj_pos_x'           : 0,
          'obj_pos_y'           : 0.02,
          'obj_mag'             : 0.5,              # size of the object
          'obj_rot'             : [[rots]],     # rotation of the object
          'tone_duration'       : 0,
          'tone_frequency'      : 40500,
          'tone_volume'         : 0,
          'tone_pulse_freq'     : 0,
          })
print(f'number of visual trials: {len(visual_conditions)}')


### auditory ###
audi_conditions = []

resp_obj = [419,412] 
tone_pulse_freq = [0,100]
tone_volume = 15 

for i in range(repetitions):
    for idx, the_obj in enumerate(resp_obj):
        audi_conditions += exp.make_conditions(stim_class=panda_obj, conditions={**block.dict(),                                               
          'obj_id'              : the_obj,
          'obj_dur'             : trial_duration,
          'obj_pos_x'           : 0,
          'obj_pos_y'           : 0.02,
          'obj_mag'             : 0,              # size of the object
          'obj_rot'             : [[rots]],     # rotation of the object
          'tone_duration'       : trial_duration,
          'tone_frequency'      : 40500,
          'tone_volume'         : tone_volume,
          'tone_pulse_freq'     : [tone_pulse_freq[idx]]
          })
print(f'number of auditory trials: {len(audi_conditions)}')


### conflicting multimodal ###
confl_conditions = []

resp_obj = [419,418,417,416,414,413,412,411]      
tone_pulse_freq = [100,100,100,100,0,0,0,0]
tone_volume = 15

for i in range(int(repetitions/2)):    ## we need fewer conflicting 10 instead of 20
    for idx, the_obj in enumerate(resp_obj):
        confl_conditions += exp.make_conditions(stim_class=panda_obj, conditions={**block.dict(),                                               
          'obj_id'              : the_obj,
          'obj_dur'             : trial_duration,
          'obj_pos_x'           : 0,
          'obj_pos_y'           : 0.02,
          'obj_mag'             : 0.5,              # size of the object
          'obj_rot'             : [[rots]],     # rotation of the object
          'tone_duration'       : trial_duration,
          'tone_frequency'      : 40500,
          'tone_volume'         : tone_volume,
          'tone_pulse_freq'     : [tone_pulse_freq[idx]]
          })
print(f'number of conflicting multimodal trials: {len(confl_conditions)}')


### unique multimodal ###

uniqmulti_conditions = []

resp_obj = [419,418,417,416,415,415,414,413,412,411]      
tone_pulse_freq = [0,0,0,0,0,100,100,100,100,100]
tone_volume = 15

rot_f = lambda: interp((np.random.rand(rand_n) - .5) * 100)
tilt_f = lambda: interp(np.random.rand(rand_n) * 100)
yaw_f = lambda: interp(np.random.rand(rand_n) * 100)

transforms_comb = [
    [[[rot_f()]], 0, 0 ], 
    [0, [[tilt_f()]], 0 ],
    [0, 0, [[yaw_f()]]],
    [[[rot_f()]], [[tilt_f()]], [[yaw_f()]]],
]

for i in range(repetitions):
    for idx, the_obj in enumerate(resp_obj):
        for the_trasnform in transforms_comb:
            uniqmulti_conditions += exp.make_conditions(stim_class=panda_obj, conditions={**block.dict(),                                               
              'obj_id'              : the_obj,
              'obj_dur'             : trial_duration,
              'obj_pos_x'           : 0,
              'obj_pos_y'           : 0.02,
              'obj_mag'             : 0.5,              # size of the object
              'obj_rot'             : the_trasnform[0], # rotation of the object
              'obj_tilt'            : the_trasnform[1], #[[tilt_f]],
              'obj_yaw'             : the_trasnform[2], #[[yaw_f]],
              'tone_duration'       : trial_duration,
              'tone_frequency'      : 40500,
              'tone_volume'         : tone_volume,
              'tone_pulse_freq'     : [tone_pulse_freq[idx]]
              })
print(f'number of unique multimodal trials: {len(uniqmulti_conditions)}')


### unique visual conditions
uniqvisual_conditions = []

resp_obj = [419,418,417,416,415,414,413,412,411]      

for i in range(repetitions):
    for idx, the_obj in enumerate(resp_obj):
        for the_trasnform in transforms_comb:
            uniqvisual_conditions += exp.make_conditions(stim_class=panda_obj, conditions={**block.dict(),                  
              'obj_id'              : the_obj,
              'obj_dur'             : trial_duration,
              'obj_pos_x'           : 0,
              'obj_pos_y'           : 0.02,
              'obj_mag'             : 0.5,              # size of the object
              'obj_rot'             : the_trasnform[0], # rotation of the object
              'obj_tilt'            : the_trasnform[1], #[[tilt_f]],
              'obj_yaw'             : the_trasnform[2], #[[yaw_f]],
              'tone_duration'       : 0,
              'tone_frequency'      : 40500,
              'tone_volume'         : 0,
              'tone_pulse_freq'     : 0,
              })
print(f'number of unique visual trials: {len(uniqvisual_conditions)}')


### shuffling conditions
panda_tones_conditions = multi_conditions + visual_conditions + audi_conditions + confl_conditions + uniqmulti_conditions + uniqvisual_conditions

print(f'total number of pandas_tones trials {len(panda_tones_conditions)}')

random.seed(0)
random.shuffle(panda_tones_conditions)

# stack conditions
conditions = panda_tones_conditions
# print(f'total task duration: {(len(dot_conditions)*0.25 + len(panda_tones_conditions)*3)/60} minutes')

# run experiments
exp.push_conditions(conditions)
exp.start()
