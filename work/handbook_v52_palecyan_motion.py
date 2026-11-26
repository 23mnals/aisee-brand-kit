"""Embed the approved pale-cyan motion review in the handbook."""
from handbook_v52_character_motion_review import read_motion_review, review_clips


REVIEW_SHA = '81c5ba45d999f92e1e7d3801e2ffdf413c910dce8ad2e19d5145c70a315a3a9d'
APPROVED_POSES = ('skate', 'report', 'soup', 'magic', 'puzzle', 'shell')


def approved_palecyan_clips(root):
    page = read_motion_review(root, 'palecyan', 1, REVIEW_SHA)
    return review_clips(page, 'palecyan', 'createPalecyanActions', APPROVED_POSES)
