import re

# Load the SVG file
input_file = 'combined_output.svg'
output_file = 'output.svg'

# Define the amount of movement
dx = 10000
dy = 2000

# Open the SVG file for reading
with open(input_file, 'r') as f:
    svg_content = f.read()

# Define a regex pattern to find all path elements
path_pattern = r'<path([^>]*)d="([^"]*)"([^>]*)\/>'

# Function to adjust the coordinates of each path
def adjust_path(match):
    attributes = match.group(1)
    d = match.group(2)
    remaining_attributes = match.group(3)

    # Split the path commands
    commands = d.split()

    # Adjust the coordinates of each command
    for i in range(len(commands)):
        if commands[i].replace('.','',1).isdigit():
            commands[i] = str(float(commands[i]) + dx) if i % 2 == 0 else str(float(commands[i]) + dy)

    # Join the modified commands back into the 'd' attribute
    adjusted_d = ' '.join(commands)

    # Return the modified path element
    return f'<path{attributes}d="{adjusted_d}"{remaining_attributes}/>'

# Use regex to find and replace paths
modified_svg_content = re.sub(path_pattern, adjust_path, svg_content)

# Write the modified SVG to a new file
with open(output_file, 'w') as f:
    f.write(modified_svg_content)
