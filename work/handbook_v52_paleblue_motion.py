"""Compose the approved pale-blue review and reuse its clips in the handbook."""
from pathlib import Path
import re

from handbook_v52_character_motion_review import read_motion_review, review_clips


REVIEW_SHAS = {
    1: 'bd04b97e8f9f6688af6e8274c21aa38f1e181f6dd5f221e6ad6ce8807432503b',
    2: '771a936819611bf807d5770bec9f6eea1556c11fad5f8401fc338335349b92ab',
}
POSES = ('paint', 'bird', 'ski', 'row', 'lantern')


def approved_paleblue_review(root):
    v1 = read_motion_review(root, 'paleblue', 1, REVIEW_SHAS[1])
    v2 = read_motion_review(root, 'paleblue', 2, REVIEW_SHAS[2])
    # Keep the exact art, timing and draw function from the approved downhill stop.
    for pattern in (
        r'<article class="motion-card" data-pose="ski".*?</article>',
        r'  function ski\(art\) \{.*?\n  \}',
        r'(?<=, ski: )\d+\.\d+',
    ):
        original, = re.findall(pattern, v1, re.S)
        v2, count = re.subn(pattern, lambda _: original, v2, flags=re.S)
        if count != 1:
            raise ValueError('Expected one ski clip in the pale-blue V2 review')
    return v2.replace('动作预览 V2</title>', '动作预览 V3</title>', 1)


def approved_paleblue_clips(root):
    return review_clips(approved_paleblue_review(root), 'paleblue', 'createPaleblueActions', POSES)


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    output = root / 'v5-2/review/预览/AISEE-paleblue-character-motion-review-v3.html'
    output.write_text(approved_paleblue_review(root), encoding='utf-8')
    print(output)
