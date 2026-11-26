"""Approved fresh-green motion versions."""
from handbook_v52_character_motion_review import read_motion_review, review_clips, review_subset


REVIEW_SHAS = {
    1: '4ff62a8f47aea5f2ace49cdd47743ef17a5406108b9d8acc8f653fd5bf1b1235',
    3: 'd3aefede1d4bf8a663599c7ffd0b658e93bab6ef1b32c434b99ea2d4b43656c3',
}
APPROVED_POSES = ('announce', 'gift', 'explorer', 'plane', 'chef', 'flower')
ARCHIVE_SUBSETS = {
    1: (('gift', 'explorer', 'plane', 'flower'), '四款人物动作'),
    3: (('announce', 'chef'), '两款人物动作'),
}


def approved_review(root, version=3):
    return read_motion_review(root, 'freshgreen', version, REVIEW_SHAS[version])


def approved_freshgreen_clips(root):
    return review_clips(approved_review(root), 'freshgreen', 'createFreshgreenActions', APPROVED_POSES)


def approved_freshgreen_archive(root, version):
    poses, label = ARCHIVE_SUBSETS[version]
    return review_subset(approved_review(root, version), poses, label)
