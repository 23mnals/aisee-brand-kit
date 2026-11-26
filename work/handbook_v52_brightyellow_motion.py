"""Embed the approved bright-yellow motion review in the handbook."""
from handbook_v52_character_motion_review import read_motion_review, review_clips


REVIEW_SHA = '44cfdb5743babe21205039678b80a389e434b2eb8519f0042eab8a3e3ff777bb'
APPROVED_POSES = ('repair', 'watering', 'drum', 'bubbles', 'bell', 'blocks')


def approved_brightyellow_clips(root):
    page = read_motion_review(root, 'brightyellow', 3, REVIEW_SHA)
    return review_clips(page, 'brightyellow', 'createBrightyellowActions', APPROVED_POSES)
