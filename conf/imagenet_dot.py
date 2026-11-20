# task 8202

from Experiments.Passive import *
from core.Behavior import *
from Stimuli.Panda import *
from Stimuli.Dot import *
from Stimuli.Images import *
from Stimuli.Movies import *
from utils.helper_functions import *
from scipy import interpolate
import random
import pandas as pd
import os
import time

stim = dj.create_virtual_module('stimuli.py', 'lab_stimuli')
imagenet = dj.create_virtual_module('imagenet.py', 'pipeline_imagenet')

interp = lambda x: interpolate.splev(np.linspace(0, len(x), 100),
                                     interpolate.splrep(np.linspace(0, len(x), len(x)), x)) if len(x) > 3 else x

# define session parameters
session_params = {
    'setup_conf_idx' : 0,
    'trial_selection': 'fixed',
    'max_res': 1000,
}

exp = Experiment()
exp.setup(logger, Behavior, session_params)


# DOTS  ### 1170 trials in total (7-8min)
key = {
    'bg_level'              : [[1, 1, 1]],
    'dot_level'             : [[0, 0, 0]],
    'dot_x'                 : list(np.array(range(-450, 451, 75))/1000),
    'dot_y'                 : list(np.array(range(-300, 301, 75))/1000),
    'dot_xsize'             : .075,
    'dot_ysize'             : .075,
    'dot_shape'             : 'rect',
    'dot_time'              : .01,
}
repeat_n = 1
dot_conditions = []
dot = Dot()
dot.photodiode = False
dot.rec_fliptimes = False
block = exp.Block(difficulty=1, next_up=1, next_down=1, trial_selection='fixed', metric='dprime', stair_up=1, stair_down=0.5)

for rep in range(0, repeat_n):
    dot_conditions += exp.make_conditions(stim_class=dot, conditions={**block.dict(), **key})
random.seed(0)
random.shuffle(dot_conditions) # randomize conditions

##########################

## IMAGENET Section

imagenet_conditions = []
image_conditions = []
movie_conditions = []

#define params that are same across trials
rng = np.random.default_rng(seed=0)
min_blank = 300
extra_blank = 200

key = {
    'image_class'          : 'imagenet',
    'presentation_time'    : 500,                        # (ms) image duration
    'intertrial_duration'   : 0,
}


# define train stimulus conditions
images = (imagenet.Album.Single() & imagenet.TargetAlbum()).fetch('image_id')
blanks = min_blank + extra_blank * rng.random(len(images))

for img, gap in zip(images, blanks):
    bg = (1,1,1)
    print
    image_conditions += exp.make_conditions(stim_class=Images(), conditions={
        **key, 
        **block.dict(), 
        'image_id': img, 
        'pre_blank_period': gap,
        'background_color': (1, 1, 1)
        })

# define test oracle stimulus conditions
images = (imagenet.Album.Oracle() & imagenet.TargetAlbum()).fetch('image_id')
blanks = min_blank + extra_blank * rng.random(len(images))

repeat_n = 10
for irep in range(0, repeat_n):
    for img, gap in zip(images, blanks):
        image_conditions += exp.make_conditions(stim_class=Images(), conditions={
            **key,**block.dict(), 
            'image_id': img, 
            'pre_blank_period': gap,
            'background_color': (1, 1, 1)
            })

image_conditions = list(rng.permutation(image_conditions))

# define movies (oracle) conditions
movies = (stim.Movie() & 'movie_class = "cinema"').fetch('movie_name')
key = {
    'clip_number'        : [20],
    'skip_time'          : [0],
    'movie_duration'     : 2000,
    'static_frame'       : False,
    'intertrial_duration': 0,
}


for mov in movies:
    movie_conditions += exp.make_conditions(stim_class=Movies(), conditions={
        **key,
        **block.dict(), 
        'movie_name': mov,
        'background_color': (0, 0, 0)
        })
movie_conditions = list(rng.permutation(movie_conditions))

# combine all conditions

def make_block_conditions(image_conditions, movie_conditions, step_size):
    # interleave images and oracle movies
    # Chunked interleave of Lists using loop + extend()
    conds = []
    n_oracle_blocks = len(movie_conditions) # 9 how many times to insert Oracle movie blocks
    n_trials = len(image_conditions)
    print(n_trials, n_oracle_blocks)
    assert n_trials % (n_oracle_blocks+1) == 0, 'Number of trials must be divisible by the number of oracle blocks + 1'
    iters = int(n_trials / step_size) + 1
    for idx in range(iters):
        #print(idx)
        start = step_size * idx
        end = step_size * (idx + 1)
        #print(start, end)
        conds.extend(image_conditions[start: end])
        if idx < n_oracle_blocks:
            conds.append(movie_conditions[idx])
    return conds


step = int(len(image_conditions) / (len(movie_conditions) + 1))
imagenet_conditions = make_block_conditions(image_conditions, movie_conditions, step)

print(f'number of total imagenet conditions: {len(imagenet_conditions)}')
print(f'imagenet duration: {(len(image_conditions)*0.9 + len(movie_conditions)*2)/60} minutes')
print(f'total task duration: {(len(dot_conditions)*0.25 + (len(image_conditions)*0.9 + len(movie_conditions)*2))/60} minutes')

conditions = dot_conditions + imagenet_conditions


# run experiments
exp.push_conditions(conditions)
exp.start()