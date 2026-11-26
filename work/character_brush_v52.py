"""Convert the See Crew's black strokes into editable pressure outlines."""
import hashlib
import math
import xml.etree.ElementTree as ET

from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from fontTools.svgLib.path.shapes import PathBuilder

SVG = '{http://www.w3.org/2000/svg}'
SHAPES = {'path', 'rect', 'circle', 'ellipse', 'polygon', 'polyline', 'line'}
STYLE = ('stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin', 'stroke-miterlimit')


class ContourPen(BasePen):
    def __init__(self):
        super().__init__(None)
        self.contours = []

    def _moveTo(self, point):
        self.points = [complex(*point)]

    def _lineTo(self, point):
        self._sample([self.points[-1], complex(*point)])

    def _qCurveToOne(self, control, point):
        self._sample([self.points[-1], complex(*control), complex(*point)])

    def _curveToOne(self, control1, control2, point):
        self._sample([self.points[-1], complex(*control1), complex(*control2), complex(*point)])

    def _sample(self, controls):
        length = sum(abs(b-a) for a, b in zip(controls, controls[1:]))
        steps = max(4, math.ceil(length/2))
        for i in range(1, steps+1):
            points = controls
            while len(points) > 1:
                points = [a+(b-a)*(i/steps) for a, b in zip(points, points[1:])]
            if abs(points[0]-self.points[-1]) > 1e-6:
                self.points.append(points[0])

    def _closePath(self):
        self.contours.append((self.points, True))

    def _endPath(self):
        self.contours.append((self.points, False))


def xy(point):
    return f'{point.real:.2f} {point.imag:.2f}'


def stroke_outline(points, closed, width, phase, cap, join, miter_limit):
    if closed and abs(points[0]-points[-1]) < 1e-6:
        points = points[:-1]
    if len(points) < 2:
        return ''
    pairs = list(zip(points, points[1:]))
    if closed:
        pairs.append((points[-1], points[0]))
    segments = [b-a for a, b in pairs]
    lengths = [abs(segment) for segment in segments]
    tangents = [segment/length for segment, length in zip(segments, lengths)]
    total, position = sum(lengths), 0
    radii = []
    for i in range(len(points)):
        t = min(1, position/total)
        if closed:
            pressure = 1+.24*math.cos(math.tau*t+phase)+.10*math.sin(math.tau*2*t+phase*.7)
        else:
            pressure = .69+.54*math.sin(math.pi*t)**.85+.16*math.sin(math.tau*t+phase)
        radii.append(width*.5*pressure)
        if i < len(lengths):
            position += lengths[i]

    def edge(reverse):
        indices = range(len(points)-1, -1, -1) if reverse else range(len(points))
        result = []
        for i in indices:
            point, radius = points[i], radii[i]
            if not closed and i in (0, len(points)-1):
                tangent = tangents[0 if i == 0 else -1]
                extension = ((-1 if i == 0 else 1)*radius*tangent) if cap == 'square' else 0
                normal = (-1j if reverse else 1j)*tangent
                result.append(('L', point+normal*radius+extension))
                continue
            incoming, outgoing = tangents[i-1], tangents[i % len(tangents)]
            if reverse:
                incoming, outgoing = -outgoing, -incoming
            a, b = 1j*incoming, 1j*outgoing
            cosine = (a.conjugate()*b).real
            cross = (incoming.conjugate()*outgoing).imag
            tip = (a+b)/(1+cosine) if cosine > -.999 else a
            if cross < -1e-6 and join == 'round' and cosine < .995:
                result.append(('L', point+a*radius))
                result.append((f'A{radius:.2f} {radius:.2f} 0 0 0 ', point+b*radius))
            elif (cross < -1e-6 and join == 'bevel') or abs(tip) > miter_limit:
                result.extend([('L', point+a*radius), ('L', point+b*radius)])
            else:
                result.append(('L', point+tip*radius))
        return result

    def chain(parts, start='M'):
        return start+xy(parts[0][1])+''.join(cmd+xy(point) for cmd, point in parts[1:])

    left, right = edge(False), edge(True)
    if closed:
        return chain(left)+'Z'+chain(right)+'Z'
    end, start = radii[-1], radii[0]
    if cap == 'round':
        return (chain(left)+chain(right, f'A{end:.2f} {end:.2f} 0 0 0 ')
                +f'A{start:.2f} {start:.2f} 0 0 0 '+xy(left[0][1])+'Z')
    return chain(left)+chain(right, 'L')+'Z'


def brush_character(svg):
    """Preserve original fills and paint order, replacing only black strokes."""
    ET.register_namespace('', SVG[1:-1])
    root = ET.fromstring(svg)
    count = 0

    def style(node, inherited):
        return {**inherited, **{key: node.attrib[key] for key in STYLE if key in node.attrib}}

    def visit(node, settings):
        nonlocal count
        for child in list(node):
            tag = child.tag.removeprefix(SVG)
            if tag in {'defs', 'clipPath', 'mask'}:
                continue
            current = style(child, settings)
            colour = current.get('stroke', '').lower()
            if tag not in SHAPES or colour not in {'#111111', '#111', '#000000', '#000', 'black'}:
                visit(child, current)
                continue
            local = ET.Element(child.tag, {k: v for k, v in child.attrib.items() if k != 'transform'})
            builder, pen = PathBuilder(), ContourPen()
            builder.add_path_from_element(local)
            parse_path(builder.paths[0], pen)
            phase = int(hashlib.sha256(builder.paths[0].encode()).hexdigest()[:8], 16)/2**32*math.tau
            width = float(current.get('stroke-width', '1'))
            outlines = [
                stroke_outline(points, closed or tag in {'circle', 'ellipse'}, width, phase+i*.9,
                               current.get('stroke-linecap', 'butt'),
                               current.get('stroke-linejoin', 'miter'),
                               float(current.get('stroke-miterlimit', 4)))
                for i, (points, closed) in enumerate(pen.contours)
            ]
            if not any(outlines):
                continue
            attributes = {key: child.attrib[key] for key in ('transform', 'clip-path', 'mask') if key in child.attrib}
            attributes.update({'d': ''.join(outlines), 'fill': colour, 'stroke': 'none',
                               'fill-rule': 'nonzero', 'data-brush-outline': ''})
            child.set('stroke', 'none')
            node.insert(list(node).index(child)+1, ET.Element(SVG+'path', attributes))
            count += 1

    visit(root, style(root, {}))
    return ET.tostring(root, encoding='unicode'), count
