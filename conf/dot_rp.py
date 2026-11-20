# Retinotopic mapping experiment

from Experiments.Passive import *
from Stimuli.Dot import *
from Behaviors.HeadFixed import *
import random

# define session parameters
session_params = {
    'trial_selection'       : 'fixed',
    'setup_conf_idx'        : 0, ## 1 for rps
    'intertrial_duration'   : 0,
}

exp = Experiment()
exp.setup(logger, HeadFixed, session_params)

# define stimulus conditions
key = {
    'bg_level'              : [[1, 1, 1]],
    'dot_level'             : [[0, 0, 0]],
    'dot_x'                 : list(np.array(range(-450, 451, 75))/1000),
    'dot_y'                 : list(np.array(range(-300, 301, 75))/1000),
    'dot_xsize'             : .075,
    'dot_ysize'             : .075,
    'dot_shape'             : 'rect',
    'dot_time'              : .25,
}

repeat_n = 10

conditions = []

dot = Dot()
dot.photodiode = False
dot.rec_fliptimes = False
block = exp.Block(difficulty=1, next_up=1, next_down=1, trial_selection='fixed', metric='dprime', stair_up=1, stair_down=0.5)

for rep in range(0, repeat_n):
    conditions += exp.make_conditions(stim_class=dot,  conditions={**block.dict(), **key})

# randomize conditions
random.seed(0)
random.shuffle(conditions)
# 
# print info
# duration of repeat_n=1: 32sec
# # for 10 repeats ~5.3minutes
print(f'number of total conditions: {len(conditions)}')
print(f'total estimated duration: {len(conditions)*0.27/60} minutes')

# run experiments
exp.push_conditions(conditions)
exp.start()
