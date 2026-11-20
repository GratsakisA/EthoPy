# task To BE decided -- simplified passive visual config (no tones)
# Visual only, smooth latents for x / y / mag / rot / tilt / yaw
# Angles are generated independently, in the same spirit as passive_multimodal_rp_v3.py.

from Experiments.Passive import *
from core.Behavior import *
from Behaviors.HeadFixed import *
from Stimuli.Panda import *
from Stimuli.Dot import *
from utils.helper_functions import *
from scipy import interpolate
from Stimuli.Images import *
from Stimuli.Movies import *
import datajoint as dj
import numpy as np
import random
import os
import sys
import copy

stim = dj.create_virtual_module('stimuli.py', 'lab_stimuli')
imagenet = dj.create_virtual_module('imagenet.py', 'pipeline_imagenet')

# ============================================================
# Session setup:  Here one changes the setup conditions (screens, Setup, Ethopy)
# ============================================================
session_params = {
    'setup_conf_idx': 0,
    'trial_selection': 'fixed',
    'max_res': 1000,
}

exp = Experiment()
exp.setup(logger, HeadFixed, session_params)

# ============================================================
# Global Not Usually tampered with BUT IMPORTANT to check if you want DOTS
# ============================================================
SEED = 23  #Seed for reproducibility
INCLUDE_DOT_BLOCK = True  # Important Write True if you want Dots
RUN_LATENT_CHECKS = False  # True if you want some sanity checks
CHECK_N = 5

random.seed(SEED)
np.random.seed(SEED)

# ============================================================
# Dot block (optional)  PUT True above but don't tamper with it
# ============================================================
dot_conditions = []
if INCLUDE_DOT_BLOCK:
    key = {
        'bg_level': [[1, 1, 1]],
        'dot_level': [[0, 0, 0]],
        'dot_x': list(np.array(range(-450, 451, 75)) / 1000),
        'dot_y': list(np.array(range(-300, 301, 75)) / 1000),
        'dot_xsize': 0.075,
        'dot_ysize': 0.075,
        'dot_shape': 'rect',
        'dot_time': 0.01,
    }

    repeat_n = 1

    dot = Dot()
    dot.photodiode = False
    dot.rec_fliptimes = False

    dot_block = exp.Block(
        difficulty=1,
        next_up=1,
        next_down=1,
        trial_selection='fixed',
        metric='dprime',
        stair_up=1,
        stair_down=0.5,
    )

    for _ in range(repeat_n):
        dot_conditions += exp.make_conditions(
            stim_class=dot,
            conditions={**dot_block.dict(), **key}
        )

    random.shuffle(dot_conditions)

# ============================================================
# Panda Parameters HERE is the juice for the User Change things to change the stims
# ============================================================
panda_obj = Panda()
panda_obj.photodiode = False
panda_obj.rec_fliptimes = False

block = exp.Block(
    difficulty=100,
    next_up=100,
    next_down=100,
    trial_selection='fixed',
    metric='dprime',
    stair_up=1,
    stair_down=0.5,
)

TRIAL_DURATION = 1000  # Duration of each trial
N_FRAMES = 100         # Number of Frames for Interp
UNIQUE_CLIPS = 10     # per object
REPEATED_CLIPS = 0     # per object
REPEAT_NUM = 0        # each repeated clip shown 10 times
OBJ_IDS = [1,2,3,4,7,8]# Choose your objects

# Bounds for position / size
X_RANGE = (-0.4, 0.4)
Y_RANGE = (-0.2, 0.2)
MAG_RANGE = (0.2, 0.5)

# Bounds for angle and wrapping
ANGLE_TOTAL_RANGE = (0, 360)
ANGLE_WRAP = False  # keep old v3 spirit; set True to wrap angles into [0, 360)

# ============================================================
# SPEED / VARIABILITY KNOBS  HERE is where one Controls the speed of latent parameters
# rand_n is the speed (number of knobs and hover_amp controls how much the obj will hover
# and hover_cycles how many cycles of hovering it will do
# ============================================================
LATENT_SPECS = {
    'x': {
        'value_range': X_RANGE,
        'rand_n': 4,
        'hover_amp': 0.010,
        'hover_cycles': 1.0,
    },
    'y': {
        'value_range': Y_RANGE,
        'rand_n': 4,
        'hover_amp': 0.005,
        'hover_cycles': 1.0,
    },
    'mag': {
        'value_range': MAG_RANGE,
        'rand_n': 4,
        'hover_amp': 0.0,
        'hover_cycles': 0.0,
    },
    'rot': {
        'rand_n': 6,
        'max_span': 120,
    },
    'tilt': {
        'rand_n': 5,
        'max_span': 120,
    },
    'yaw': {
        'rand_n': 5,
        'max_span': 120,
    },
}

# ============================================================
# Helpers  USUALLY you don't need to look at them 
# ============================================================
def interp_trace(x, n_frames=N_FRAMES):
    x = np.asarray(x, dtype=float)
    if len(x) > 3:
        return np.asarray(
            interpolate.splev(
                np.linspace(0, len(x), n_frames),
                interpolate.splrep(np.linspace(0, len(x), len(x)), x)
            ),
            dtype=float,
        )
    xp = np.linspace(0, 1, len(x))
    xnew = np.linspace(0, 1, n_frames)
    return np.asarray(np.interp(xnew, xp, x), dtype=float)


def pack_trace(trace):
    """
    Keep the same nesting style as the old angle traces: [[trace]].
    """
    return [[np.asarray(trace, dtype=float)]]


def reflect_into_range(trace, low, high, n_iter=4):
    trace = np.asarray(trace, dtype=float).copy()
    for _ in range(n_iter):
        trace = np.where(trace < low,  2*low  - trace, trace)
        trace = np.where(trace > high, 2*high - trace, trace)
    return np.clip(trace, low, high)


def make_linear_latent(value_range, rand_n, hover_amp=0.0, hover_cycles=0.0, edge_margin_frac=0.08):
    low, high = value_range
    span = high - low

    # keep knots away from the edges
    margin = max(edge_margin_frac * span, 2.0 * hover_amp)
    inner_low = low + margin
    inner_high = high - margin

    # fallback in case the margin gets too large
    if inner_low >= inner_high:
        inner_low = low + 0.2 * span
        inner_high = high - 0.2 * span

    knots = np.random.uniform(inner_low, inner_high, rand_n)
    trace = interp_trace(knots)

    if hover_amp > 0 and hover_cycles > 0:
        t = np.linspace(0, 2 * np.pi * hover_cycles, len(trace))
        phase = np.random.uniform(0, 2 * np.pi)
        trace = trace + hover_amp * np.sin(t + phase)

    # reflect overshoots instead of piling them onto the exact edge
    trace = reflect_into_range(trace, low, high)
    return trace

def make_bounded_curve(rand_n=7, total_range=(0, 360), max_span=90, wrap=False):
    start = np.random.uniform(total_range[0], total_range[1])
    span = np.random.uniform(max_span * 0.5, max_span)
    points = np.random.uniform(start, start + span, rand_n)
    curve = interp_trace(points)

    if wrap:
        curve = np.mod(curve, total_range[1])

    return curve


def generate_visual_latents():
    x = make_linear_latent(**LATENT_SPECS['x'])
    y = make_linear_latent(**LATENT_SPECS['y'])
    mag = make_linear_latent(**LATENT_SPECS['mag'])

    rot = make_bounded_curve(
        rand_n=LATENT_SPECS['rot']['rand_n'],
        total_range=ANGLE_TOTAL_RANGE,
        max_span=LATENT_SPECS['rot']['max_span'],
        wrap=ANGLE_WRAP,
    )
    tilt = make_bounded_curve(
        rand_n=LATENT_SPECS['tilt']['rand_n'],
        total_range=ANGLE_TOTAL_RANGE,
        max_span=LATENT_SPECS['tilt']['max_span'],
        wrap=ANGLE_WRAP,
    )
    yaw = make_bounded_curve(
        rand_n=LATENT_SPECS['yaw']['rand_n'],
        total_range=ANGLE_TOTAL_RANGE,
        max_span=LATENT_SPECS['yaw']['max_span'],
        wrap=ANGLE_WRAP,
    )

    return {
        'obj_pos_x': pack_trace(x),
        'obj_pos_y': pack_trace(y),
        'obj_mag': pack_trace(mag),
        'obj_rot': pack_trace(rot),
        'obj_tilt': pack_trace(tilt),
        'obj_yaw': pack_trace(yaw),
        'background_color': (0.4, 0.4, 0.4),  # 0 is black, 1 is white
        'ambient_color': (0.1, 0.1, 0.1, 0),
    }


def unpack_trace(x):
    return np.asarray(x[0][0], dtype=float)


def sanity_check_one(latents, label=''):
    names = ['obj_pos_x', 'obj_pos_y', 'obj_mag', 'obj_rot', 'obj_tilt', 'obj_yaw']
    arrs = {k: unpack_trace(latents[k]) for k in names}

    for k, arr in arrs.items():
        assert arr.ndim == 1, f'{label}{k}: expected 1D trace, got shape {arr.shape}'
        assert len(arr) == N_FRAMES, f'{label}{k}: expected {N_FRAMES} frames, got {len(arr)}'
        assert np.all(np.isfinite(arr)), f'{label}{k}: contains non-finite values'

    assert np.all((arrs['obj_pos_x'] >= X_RANGE[0]) & (arrs['obj_pos_x'] <= X_RANGE[1])), 'x out of bounds'
    assert np.all((arrs['obj_pos_y'] >= Y_RANGE[0]) & (arrs['obj_pos_y'] <= Y_RANGE[1])), 'y out of bounds'
    assert np.all((arrs['obj_mag'] >= MAG_RANGE[0]) & (arrs['obj_mag'] <= MAG_RANGE[1])), 'mag out of bounds'

    print(f'[{label}]')
    for k in names:
        arr = arrs[k]
        print(f'  {k:9s} min={arr.min():7.3f} max={arr.max():7.3f} std={arr.std():7.3f}')

    angle_names = ['obj_rot', 'obj_tilt', 'obj_yaw']
    for i in range(len(angle_names)):
        for j in range(i + 1, len(angle_names)):
            a = arrs[angle_names[i]]
            b = arrs[angle_names[j]]
            corr = np.corrcoef(a, b)[0, 1]
            print(f'  corr({angle_names[i]}, {angle_names[j]}) = {corr: .3f}')

def make_light_pair(base_idx, n_base):
    """
    One light source fixed, one source varies across base clips.
    If you later shuffle all trials globally, this will NOT drift slowly in session time;
    it will only span the light space across the set of clips.
    """
    az2 = np.linspace(-90, 90, n_base)[base_idx]
    az3 = np.linspace(-20, 20, n_base)[base_idx]
    
    dir1 = np.array([az2, az3, 0.0])   # varying source 
    dir2 = np.array([0, -20.0, 0.0])   # fixed source

    return [[dir1, dir2]]

def run_latent_checks(n=CHECK_N):
    print('Running latent sanity checks...')
    for i in range(n):
        latents = generate_visual_latents()
        sanity_check_one(latents, label=f'trial_{i}')
    print('Sanity checks passed.')


def generate_base_visual_clip(base_idx, n_base):
    latents = generate_visual_latents()
    return {
        'light_dir': make_light_pair(base_idx, n_base),
        **latents,
    }


def build_visual_trial(obj_id, base_clip):
    return {
        **block.dict(),
        'obj_id': obj_id,
        'obj_dur': TRIAL_DURATION,
        **copy.deepcopy(base_clip),
    }

if RUN_LATENT_CHECKS:
    run_latent_checks()


# ============================================================
# Conditions Building
# ============================================================

visual_conditions = []

N_BASE = UNIQUE_CLIPS + REPEATED_CLIPS

# --- session-wide base banks ---
unique_bank = [
    generate_base_visual_clip(base_idx=i, n_base=N_BASE)
    for i in range(UNIQUE_CLIPS)
]

repeated_bank = [
    generate_base_visual_clip(base_idx=UNIQUE_CLIPS + i, n_base=N_BASE)
    for i in range(REPEATED_CLIPS)
]

# --- unique clips: same trajectory/light for all objects, only obj_id changes ---
for base_clip in unique_bank:
    for the_obj in OBJ_IDS:
        visual_conditions += exp.make_conditions(
            stim_class=panda_obj,
            conditions=build_visual_trial(the_obj, base_clip)
        )

# --- repeated clips: same repeated trajectory/light for all objects, repeated REPEAT_NUM times ---
for base_clip in repeated_bank:
    for _ in range(REPEAT_NUM):
        for the_obj in OBJ_IDS:
            visual_conditions += exp.make_conditions(
                stim_class=panda_obj,
                conditions=build_visual_trial(the_obj, base_clip)
            )

print(f'unique per object    : {UNIQUE_CLIPS}')
print(f'repeated clips/object: {REPEATED_CLIPS}')
print(f'repeats per clip     : {REPEAT_NUM}')
print(f'objects              : {len(OBJ_IDS)}')
print(f'number of visual trials: {len(visual_conditions)}')

random.shuffle(visual_conditions)

# ============================================================
# ImageNet section
# ============================================================
imagenet_conditions = []
image_conditions = []
movie_conditions = []

img_block = exp.Block(
    difficulty=1,
    next_up=1,
    next_down=1,
    trial_selection='fixed',
    metric='dprime',
    stair_up=1,
    stair_down=0.5,
)

rng = np.random.default_rng(SEED)

min_blank = 300
extra_blank = 200

img_key = {
    'image_class': 'imagenet',
    'presentation_time': 500,
    'intertrial_duration': 0,
}

# ---------------------------
# Single-pass ImageNet images
# ---------------------------
single_images = (imagenet.Album.Single() & imagenet.TargetAlbum()).fetch('image_id')
blanks = min_blank + extra_blank * rng.random(len(single_images))

img_stim = Images()
img_stim.photodiode = False
img_stim.rec_fliptimes = False

for img, gap in zip(single_images, blanks):
    image_conditions += exp.make_conditions(
        stim_class=img_stim,
        conditions={
            **img_block.dict(),
            **img_key,
            'image_id': img,
            'pre_blank_period': gap,
        }
    )

# ---------------------------
# Oracle ImageNet images
# ---------------------------
oracle_images = (imagenet.Album.Oracle() & imagenet.TargetAlbum()).fetch('image_id')
blanks = min_blank + extra_blank * rng.random(len(oracle_images))

oracle_repeat_n = 10
for _ in range(oracle_repeat_n):
    for img, gap in zip(oracle_images, blanks):
        image_conditions += exp.make_conditions(
            stim_class=img_stim,
            conditions={
                **img_block.dict(),
                **img_key,
                'image_id': img,
                'pre_blank_period': gap,
            }
        )

image_conditions = list(rng.permutation(image_conditions))

# ---------------------------
# Oracle movies
# ---------------------------
movie_stim = Movies()
movie_stim.photodiode = False
movie_stim.rec_fliptimes = False

movies = (stim.Movie() & 'movie_class = "cinema"').fetch('movie_name')

movie_key = {
    'clip_number': [20],
    'skip_time': [0],
    'movie_duration': 2000,
    'static_frame': False,
    'intertrial_duration': 0,
}

for mov in movies:
    movie_conditions += exp.make_conditions(
        stim_class=movie_stim,
        conditions={
            **img_block.dict(),
            **movie_key,
            'movie_name': mov,
        }
    )

movie_conditions = list(rng.permutation(movie_conditions))

# ---------------------------
# Interleave images and movies
# ---------------------------
def make_block_conditions(image_conditions, movie_conditions, step_size):
    conds = []
    n_oracle_blocks = len(movie_conditions)
    n_trials = len(image_conditions)

    print('imagenet image trials:', n_trials)
    print('imagenet oracle movie blocks:', n_oracle_blocks)

    assert n_trials % (n_oracle_blocks + 1) == 0, \
        'Number of image trials must be divisible by number of movie blocks + 1'

    iters = int(n_trials / step_size) + 1
    for idx in range(iters):
        start = step_size * idx
        end = step_size * (idx + 1)
        conds.extend(image_conditions[start:end])
        if idx < n_oracle_blocks:
            conds.append(movie_conditions[idx])

    return conds


step = int(len(image_conditions) / (len(movie_conditions) + 1))
imagenet_conditions = make_block_conditions(image_conditions, movie_conditions, step)

print(f'number of total imagenet conditions: {len(imagenet_conditions)}')
print(f'imagenet duration (approx): {(len(image_conditions)*0.9 + len(movie_conditions)*2)/60:.2f} minutes')

conditions = dot_conditions + visual_conditions + imagenet_conditions

if INCLUDE_DOT_BLOCK:
    total_minutes = (len(dot_conditions) * 0.25 + len(visual_conditions) * 3) / 60
else:
    total_minutes = (len(visual_conditions) * 3) / 60

print(f'total task duration: {total_minutes:.2f} minutes')

exp.push_conditions(conditions)
exp.start()
