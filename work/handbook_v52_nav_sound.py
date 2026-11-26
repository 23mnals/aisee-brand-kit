"""Render the handbook's navigation state and interaction sound controls."""
from pathlib import Path
import re


SOUND_SWITCH = '<div class="book-sound-toggle"></div>'
STYLE_TAG = '<style id="handbook-nav-sound-style">'
SCRIPT_TAG = '<script id="handbook-nav-sound-script">'


def design_token_declarations(token_values, names):
    pending = set(names)
    resolved = {}
    while pending:
        name = pending.pop()
        if name not in resolved:
            resolved[name] = token_values[name]
            pending.update(re.findall(r'var\((--[\w-]+)\)', resolved[name]))
    return ''.join(f'{name}:{resolved[name]};' for name in sorted(resolved))


def toggle_styles(design_system, components, token_values, selector):
    toggle = components[components.index('.aisee-toggle {'):components.index('.aisee-tabs {')]
    base = (design_system / 'src/styles/base.css').read_text()
    sr_only = re.search(r'\.aisee-sr-only, \.aisee-visually-hidden \{[^}]+\}', base)[0]
    tokens = design_token_declarations(token_values, re.findall(r'var\((--aisee-[\w-]+)\)', toggle))
    return f'{selector}{{{tokens}}}\n{sr_only}\n{toggle}'


def navigation_sound_components(design_system, components, token_values):
    work = Path(__file__).resolve().parent
    css = toggle_styles(design_system, components, token_values, '.book-sound-toggle,#asset-motion-toggle,.see-variants')
    css += (work / 'handbook_v52_nav_sound.css').read_text()
    script = (work / 'handbook_v52_nav_sound.js').read_text()
    return css, script


def apply_navigation_sound(page, css, script):
    if SCRIPT_TAG in page or STYLE_TAG in page:
        raise ValueError('Navigation sounds have already been embedded')
    if 'id="handbook-gallery-script"' not in page:
        raise ValueError('Embed the gallery before navigation sounds')
    changes = (
        ('<button id="menu-toggle"', SOUND_SWITCH + '<button id="menu-toggle"'),
        ('</nav></aside><main', '</nav>' + SOUND_SWITCH + '</aside><main'),
        ('</head>', STYLE_TAG + css + '</style></head>'),
        ('</body>', SCRIPT_TAG + script + '</script></body>'),
    )
    for original, updated in changes:
        if page.count(original) != 1:
            raise ValueError(f'Expected one handbook insertion point: {original}')
        page = page.replace(original, updated, 1)
    return page
