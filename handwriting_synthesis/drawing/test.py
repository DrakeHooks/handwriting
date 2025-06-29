import svgwrite
from svgpathtools import svg2paths, parse_path

def arrange_svgs(svg_files, canvas_size, positions, scale_factor=1.0):
    dwg = svgwrite.Drawing(filename='arranged_output.svg', size=canvas_size)

    for svg_file, position in zip(svg_files, positions):
        x, y = position
        paths, _ = svg2paths(svg_file)  # Correct function name from svgpathtools
        for path in paths:
            translated_path = parse_path(path.d()).translated(complex(x * scale_factor, y * scale_factor))  # Apply scaling factor
            dwg.add(dwg.path(d=translated_path.d(), fill="none", stroke="black"))

    dwg.save()

if __name__ == "__main__":
    # List of SVG files
    svg_files = ['generated_0.svg', 'generated_1.svg', 'generated_2.svg', 'generated_3.svg', 'generated_4.svg', 'generated_5.svg', 'generated_6.svg', 'generated_7.svg', 'generated_8.svg', 'generated_9.svg', 'generated_10.svg', 'generated_11.svg']

    # Define the canvas size
    canvas_width = 1980
    canvas_height = 1980
    canvas_size = (canvas_width, canvas_height)

    # Define positions for each SVG file on the canvas
    positions = [(10, 10), (10, 80), (10, 190), (440, 190), (725, 190), (10, 140), (10, 260), (10, 320), (10, 380), (10, 430), (10, 490), (10, 575)]
    # Define a scaling factor


    # Arrange SVGs on the canvas
    arrange_svgs(svg_files, canvas_size, positions)
