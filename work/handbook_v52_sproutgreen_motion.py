"""Approved sprout-green motion versions."""
from handbook_v52_character_motion_review import read_motion_review, review_clips, review_subset


REVIEW_SHAS = {
    1: 'eb16223bb4e292d0453a76686c66f8ee58e522e77625327a738cd3ffb25bfaf1',
    3: '65456fe396b4c42d043d18bf112d81a39dfd8ac19156273948566574ee881208',
}
APPROVED_SUBSETS = {1: ('painter', 'summer', 'trophy'), 3: ('growth', 'graduate', 'coffee')}
APPROVED_POSES = ('painter', 'summer', 'growth', 'trophy', 'graduate', 'coffee')


def approved_review(root, version=3):
    return read_motion_review(root, 'sproutgreen', version, REVIEW_SHAS[version])


def approved_sproutgreen_clips(root):
    return review_clips(approved_review(root), 'sproutgreen', 'createSproutgreenActions', APPROVED_POSES)


def approved_sproutgreen_archive(root, version):
    return review_subset(approved_review(root, version), APPROVED_SUBSETS[version], '三款人物动作')
