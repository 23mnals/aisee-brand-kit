"""Embed the approved mist-grey motion review in the handbook."""
from handbook_v52_character_motion_review import read_motion_review, review_clips


REVIEW_SHA = 'e4e1ed560b1c5e569cf357e269920a939fa3f566816ba8c0413f676a44560a70'
APPROVED_POSES = ('luggage', 'timer', 'trend', 'moon', 'broom', 'citations')


def approved_mistgrey_clips(root):
    page = read_motion_review(root, 'mistgrey', 3, REVIEW_SHA)
    return review_clips(page, 'mistgrey', 'createMistgreyActions', APPROVED_POSES)
