import numpy as np
from svgpathtools import svg2paths, parse_path

def merge_svg_files(input_files, output_file, line_height=50, view_width=600, view_height=800):
    combined_paths = []
    y_offset = 0  # Initialize the y-coordinate offset
    for file_name in input_files:
        paths, _ = svg2paths(file_name)
        for path in paths:
            translated_path = parse_path(path.d().replace("y0", f"y{y_offset}"))  # Update y-coordinates in path
            combined_paths.append(translated_path)
        y_offset -= line_height  # Update y-coordinate offset for the next line

    # Construct the SVG XML content with the specified viewbox
    svg_content = f'<svg viewBox="0 0 {view_width} {abs(y_offset) + view_height}" xmlns="http://www.w3.org/2000/svg">'
    for path in combined_paths:
        svg_content += path.d()
    svg_content += '</svg>'

    # Write the SVG content to the output file
    with open(output_file, 'w') as f:
        f.write(svg_content)

if __name__ == '__main__':
    # Example usage
    input_files = ["generated_0.svg", "generated_1.svg", "generated_3.svg"]  # List of input SVG files
    output_file = "combined_output.svg"  # Output SVG file
    line_height = 50  # Height of each line
    view_width = 600  # Width of the viewbox
    view_height = 800  # Height of the viewbox

    merge_svg_files(input_files, output_file, line_height=line_height, view_width=view_width, view_height=view_height)
