"""Two bold-accessory variants; preserve the approved lime-green body and eye."""
import hashlib
import json
import xml.etree.ElementTree as ET


def build_limegreen_colourful_pair(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    source = root/'v5-2/review/character-svg/avatar-a5d500-magnifier-review.svg'
    tree = ET.parse(source)
    body = tree.find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    defs = ET.tostring(tree.find('.//s:defs', ns), encoding='unicode')
    result = {}
    props = {
        'flag': ('彩旗出发',
            '<defs><clipPath id="scarf-stripe-clip"><path d="M84 122 Q140 135 196 122 L198 134 Q143 148 81 135Z"/></clipPath></defs>'
            '<g id="scarf-layer" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<path d="M84 122 Q140 135 196 122 L198 134 Q143 148 81 135Z" fill="#FC594C" stroke="none"/>'
            '<g clip-path="url(#scarf-stripe-clip)"><path id="scarf-stripes" d="M99 116 L98 148 M120 120 L119 151 M145 122 L145 152 M171 120 L173 149" fill="none" stroke="#FFB9B9" stroke-width="5"/></g>'
            '<path id="scarf-outline" d="M84 122 Q140 135 196 122 L198 134 Q143 148 81 135Z" fill="none"/></g>'
            '<g id="arm-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round">'
            '<path id="flag-arm" d="M198 151 C215 165 230 157 214 145"/></g>'
            '<g id="flag-layer" stroke="#111111" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M199 62 L216 166" fill="none"/>'
            '<path d="M199 62 C221 52 234 77 255 66 L253 101 C232 112 222 90 205 100Z" fill="#4353FF"/>'
            '<path d="M226 70 L230 78 L239 80 L232 86 L233 95 L225 90 L217 94 L219 85 L213 79 L222 78Z" fill="#FFE253" stroke-width="1.8"/>'
            '<circle id="flag-hand" cx="214" cy="145" r="4.4" fill="#FFFCFA"/></g>'),
        'party': ('派对时刻',
            '<defs><clipPath id="party-hat-clip"><path d="M123 34 L101 79 Q133 85 166 72Z"/></clipPath></defs>'
            '<g id="hat-layer" transform="translate(0 -4) rotate(-10 133 76)" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<path d="M123 34 L101 79 Q133 85 166 72Z" fill="#8D57EA"/>'
            '<g clip-path="url(#party-hat-clip)" stroke="#FF88B5" stroke-width="8">'
            '<path d="M105 51 L155 35 M100 69 L166 48 M104 88 L174 65"/></g>'
            '<path d="M123 34 L101 79 Q133 85 166 72Z" fill="none"/>'
            '<circle cx="123" cy="33" r="6.3" fill="#FFE253"/></g>'
            '<g id="arm-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round">'
            '<path d="M196 147 Q212 156 211 139"/></g>'
            '<defs><clipPath id="horn-stripe-clip"><path d="M202 132 L237 117 L241 133 L205 141Z"/></clipPath></defs>'
            '<g id="party-horn" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<path d="M202 132 L237 117 L241 133 L205 141Z" fill="#A7CBF6" stroke="none"/>'
            '<g clip-path="url(#horn-stripe-clip)"><path id="horn-stripe" d="M223 115 L231 144" fill="none" stroke="#FF88B5" stroke-width="6"/></g>'
            '<path id="horn-outline" d="M202 132 L237 117 L241 133 L205 141Z" fill="none"/>'
            '<ellipse cx="239" cy="125" rx="4.5" ry="8.2" transform="rotate(-15 239 125)" fill="#FFE253"/>'
            '<circle cx="211" cy="141" r="4.3" fill="#FFFCFA"/></g>'
            '<g id="confetti" stroke="#111111" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M78 63 L83 69 L78 76 L73 70Z" fill="#FC594C"/>'
            '<path d="M181 48 L187 44 L190 51 L184 55Z" fill="#A7CBF6"/>'
            '<path d="M203 87 Q210 92 215 84" fill="none" stroke="#8D57EA" stroke-width="3.2"/>'
            '<path d="M64 99 L69 94" stroke="#FC594C" stroke-width="3"/></g>'),
    }
    for pose, (name, prop) in props.items():
        eye = tree.find('.//s:g[@id="eye-layer"]', ns)
        pupil = eye.find('.//s:circle', ns)
        pupil.set('id', pose+'-pupil')
        pupil.set('cx', str(32+(152-140)/8.9))
        pupil.set('cy', str(29.5856+(101-104)/8.9))
        rear = (
            '<g id="scarf-tail-layer" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<path id="scarf-tail" d="M88 125 L55 144 L64 159 L98 137Z" fill="#8D57EA"/></g>'
        ) if pose == 'flag' else ''
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>青柠绿小 see · {name}</title>'
            '<desc>青柠绿身体保持原路径、高度与基线，配饰使用更鲜明的头像色库撞色，动作参考 See Crew 旗手与派对角色。</desc>'
            f'{defs}{rear}<g id="body-layer"><path d="{body}" fill="#A5D500"/></g>'
            f'{ET.tostring(eye, encoding="unicode")}{prop}</svg>'
        )
        folder = root/'v5-2/review'
        approval_file = folder/f'avatar-a5d500-{pose}-approval.json'
        approval = json.loads(approval_file.read_text()) if approval_file.exists() else None
        if approval:
            assert approval['svgSha256'] == hashlib.sha256(svg.encode()).hexdigest(), 'Approved colourful pose must not change silently'
        (folder/f'character-svg/avatar-a5d500-{pose}-review.svg').write_text(svg)
        (folder/f'avatar-a5d500-{pose}-source.json').write_text(json.dumps({
            'id': f'avatar-a5d500-{pose}-review', 'name': name,
            'status': 'approved' if approval else 'pending-user-review', 'approved': bool(approval), 'approval': approval,
            'colour': '#A5D500', 'bodyPath': body, 'bodyHeight': 112.5, 'baseline': 176,
            'bodyTransform': 'none', 'reference': str(source.relative_to(root)),
            'actionReference': 'User-provided See Crew V3 B14 flag / B15 party',
            'accessoryColours': ['#4353FF', '#FC594C', '#8D57EA', '#FF88B5', '#A7CBF6', '#FFE253'],
            'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'],
            'revision': 'Party hat raised 8px relative to previous draft; tilted brim remains on the crown.' if pose=='party' else 'Clipped accessory stripes; redrawn final outlines; scarf tail behind the body at left, raised flag arm at right',
            'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
        }, ensure_ascii=False, indent=2))
        result[pose] = svg
    return result
