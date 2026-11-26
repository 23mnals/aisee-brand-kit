"""Reuse approved hot-pink scenes from the frozen V1 and V2 reviews."""
import re

from handbook_v52_character_motion_review import read_motion_review, review_clips, review_subset


REVIEW_SHA = 'ac02767fde05eeb9c94df741deddd97bb886681eb1997ba3dce7271243193475'
V2_SHA = 'b37ded57b59bcbd7f9f8580bcd5e0541496533e8f07a608c081fd3dbd3c3b871'
APPROVED_POSES = ('answers', 'bow')
V2_POSES = ('mentions', 'balloons')


def approved_hotpink_review(root):
    return read_motion_review(root, 'hotpink', 1, REVIEW_SHA)


def approved_hotpink_clips(root):
    # Bow is mounted by the existing V6 Banner player.
    v1 = approved_hotpink_review(root)
    v2 = read_motion_review(root, 'hotpink', 2, V2_SHA)
    factory = 'createHotpinkActions'
    if review_clips(v1, 'hotpink', factory, ('answers',)) != review_clips(v2, 'hotpink', factory, ('answers',)):
        raise ValueError('The approved answers clip changed in hot-pink V2')
    return review_clips(v2, 'hotpink', factory, ('answers', *V2_POSES))


def approved_hotpink_archive(root):
    return review_subset(approved_hotpink_review(root), APPROVED_POSES, '两款人物动作')


def approved_hotpink_v2_archive(root):
    page = review_subset(read_motion_review(root, 'hotpink', 2, V2_SHA), V2_POSES, '两款人物动作')
    start = page.index('  const scene = document.querySelector')
    end = page.index('  const part =', start)
    banner = page[start:end]
    # The independent clips share the Banner's geometry helpers without a Banner scene.
    constants = re.findall(r'^const (?:clamp|mix|ease|format) = [^\n]+', banner, re.M)
    functions = ('sample', 'bendOutline', 'cubic', 'curveDirection', 'articulatedArm', 'transform', 'transformPoint')
    geometry = [re.search(fr'^function {name}\(.*?\n}}', banner, re.M | re.S)[0] for name in functions]
    if len(constants) != 4:
        raise ValueError('Expected the four shared geometry constants')
    return page[:start] + '\n\n'.join(constants + geometry) + '\n\n' + page[end:]
