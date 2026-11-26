"""Embed the approved pale-yellow motion review in the handbook."""
from handbook_v52_character_motion_review import read_motion_review, review_clips


REVIEW_SHA = 'f3250322ee6ef3c7b9d0acf60d401ad20b363dbe21fb6b7007915466f2a54a31'
APPROVED_POSES = ('icecream', 'ukulele', 'letter', 'tray', 'pinwheel')


def approved_paleyellow_clips(root):
    # The kite already uses its original Banner action in the gallery.
    page = read_motion_review(root, 'paleyellow', 1, REVIEW_SHA)
    return review_clips(page, 'paleyellow', 'createPaleyellowActions', APPROVED_POSES)
