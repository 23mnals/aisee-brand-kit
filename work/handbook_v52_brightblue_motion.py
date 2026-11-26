"""Embed the approved bright-blue review in the handbook."""
from handbook_v52_character_motion_review import read_motion_review, review_clips


REVIEW_SHA = 'ed1b9e95a579782bd4e3f2e1635af3292fbdac651122ee912b73ce989d129c2f'
APPROVAL_QUOTE = '蓝色可同步到现有人物列表里'
POSES = ('magnet', 'tape', 'top', 'chick', 'globe', 'keyboard')


def approved_brightblue_clips(root):
    page = read_motion_review(root, 'brightblue', 1, REVIEW_SHA)
    return review_clips(page, 'brightblue', 'createBrightblueActions', POSES)
