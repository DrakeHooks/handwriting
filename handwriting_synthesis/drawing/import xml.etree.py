import svgpathtools as svg

# Load the SVG file
doc = svg.svg2paths('combined_output.svg')

# Define the amount of movement
dx = 10
dy = 20

# Move each path
for path in doc:
    for segment in path:
        for i in range(len(segment)):
            segment[i] += dx + dy * 1j  # Adjust the coordinates

# Save the modified SVG to a new file
svg.save_paths('output.svg', doc)  # Corrected function name here
