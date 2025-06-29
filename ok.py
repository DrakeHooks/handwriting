from svgpathtools import svg2paths, parse_path
import svgwrite

# Load the combined_output.svg file
input_file = 'combined_output.svg'
output_file = 'spaced_combined_output.svg'

# Parse the SVG file to extract paths
paths, attributes = svg2paths(input_file)

# Define spacing between paths
spacing = 20  # Adjust as needed

# Initialize y-coordinate for the first path
y_coordinate = 0

# Adjust the position of each path to create spacing
for path in paths:
    # Translate the path vertically to add spacing
    path = path.translated(0, y_coordinate)
    # Increment the y-coordinate for the next path
    y_coordinate += path.length() + spacing

# Create a new SVG file with adjusted paths
dwg = svgwrite.Drawing(filename=output_file)
for path in paths:
    dwg.add(dwg.path(d=path.d(), fill="none", stroke="black"))

# Save the spaced SVG file
dwg.save()
