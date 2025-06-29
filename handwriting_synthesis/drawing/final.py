from svgpathtools import svg2paths, Line, Path, wsvg
import numpy as np

# Load the combined_output_modified.svg file
paths, attributes = svg2paths('combined_output_modified.svg')

# Define the desired order of paths (indices start from 0)
desired_order = [3, 4, 1, 2, 5, 6, 7, 8, 9]  # Example: swap the order of 2nd and 3rd paths

# Calculate translation for each path
translations = [np.array([0, 0])] * len(paths)  # Initialize translations with zeros

for i, index in enumerate(desired_order):
    # Skip if the path is already in the desired position
    if index == i:
        continue

    # Calculate translation required to move the path to the desired position
    current_end = paths[i][-1].end
    desired_start = paths[index][0].start
    translations[i] = desired_start - current_end

# Translate each path
for i, (path, translation) in enumerate(zip(paths, translations)):
    # Skip if no translation is required
    if np.all(translation == 0):
        continue

    # Translate each point in the path
    translated_segments = []
    for segment in path:
        start = segment.start + translation
        end = segment.end + translation
        translated_segment = Line(start, end)
        translated_segments.append(translated_segment)

    # Create a new Path object with the translated line segments
    translated_path = Path(*translated_segments)

    # Update the paths list with the translated path
    paths[i] = translated_path

# Save the modified SVG file
wsvg(paths, attributes=attributes, filename='combined_output_reordered.svg')
