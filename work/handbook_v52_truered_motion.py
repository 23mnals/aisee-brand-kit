"""Embed the approved true-red motion review in the handbook."""
from handbook_v52_character_motion_review import read_motion_review, review_clips


REVIEW_SHA = '8d03f7cddb8062d53845de7078f182090c4a02a85b958fee00c49ef585207296'
APPROVAL_QUOTE = '用 B'
# The review shows two towel takes; the user chose B for the handbook's towel character.
POSES = ('racket', 'compare', 'sources', 'cart', 'towelb', 'conduct')
ASSETS = {'towelb': 'towel'}


def approved_truered_clips(root):
    page = read_motion_review(root, 'truered', 1, REVIEW_SHA)
    factory, clips = review_clips(page, 'truered', 'createTrueredActions', POSES)
    for pose, asset in ASSETS.items():
        clip = clips.pop(f'avatar-truered-{pose}')
        clip['name'] = clip['name'].removesuffix(' B')
        clips[f'avatar-truered-{asset}'] = clip
    return factory, clips
