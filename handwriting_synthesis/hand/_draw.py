import numpy as np
import svgwrite
from handwriting_synthesis import drawing

def _draw(strokes, lines, filename, stroke_colors=None, stroke_widths=None):
    stroke_colors = stroke_colors or ['black'] * len(lines)
    stroke_widths = stroke_widths or [1] * len(lines)

    line_height = 90
    view_width = 1000
    view_height = line_height * (len(strokes) + 1)

    dwg = svgwrite.Drawing(filename=filename)
    dwg.viewbox(width=view_width, height=view_height)

    max_line_width = max(len(line) for line in lines) * 40  # Assuming average width of a character is 40 units

    # Set initial_x to 0 for left alignment
    initial_x = 0
    initial_y = 0

    for offsets, line, color, width in zip(strokes, lines, stroke_colors, stroke_widths):

        if not line:
            initial_y -= line_height
            continue

        offsets[:, :2] *= 3.5
        strokes = drawing.offsets_to_coords(offsets)
        strokes = drawing.denoise(strokes)
        strokes[:, :2] = drawing.align(strokes[:, :2])

        strokes[:, 1] *= -1
        strokes[:, :2] -= np.array([strokes[:, :2].min(axis=0)]) + np.array([initial_x, initial_y])
        strokes[:, 0] -= strokes[:, 0].min() + initial_x

        prev_eos = 1.0
        p = "M{},{} ".format(0, 0)
        for x, y, eos in zip(*strokes.T):
            p += '{}{},{} '.format('M' if prev_eos == 1.0 else 'L', x, y)
            prev_eos = eos
        path = svgwrite.path.Path(p)
        path = path.stroke(color=color, width=width, linecap='round').fill("none")
        dwg.add(path)

        initial_y -= line_height

    dwg.save()
