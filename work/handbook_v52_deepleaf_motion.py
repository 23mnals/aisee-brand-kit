"""Approved deep-leaf-green motion versions."""
from handbook_v52_character_motion_review import read_motion_review, review_clips, review_subset


REVIEW_SHAS = {
    1: '3de2d3747395f75a58b571831dc1eb9415a9084f650c9223962c1249ae68e870',
    2: '2a14918f8ad4659bbd376f3eaf78cadd783307e87eaca4561319dcaa06de75fe',
}
APPROVED_POSES = ('graduate', 'telescope', 'cheer', 'idea', 'umbrella', 'sleep')
ARCHIVE_SUBSETS = {
    1: (('idea', 'umbrella'), '两款人物动作'),
    2: (('graduate', 'telescope', 'cheer', 'sleep'), '四款人物动作'),
}


def approved_review(root, version=2):
    return read_motion_review(root, 'deepleaf', version, REVIEW_SHAS[version])


def approved_deepleaf_clips(root):
    return review_clips(approved_review(root), 'deepleaf', 'createDeepleafActions', APPROVED_POSES)


def approved_deepleaf_archive(root, version=1):
    poses, label = ARCHIVE_SUBSETS[version]
    return review_subset(approved_review(root, version), poses, label)
