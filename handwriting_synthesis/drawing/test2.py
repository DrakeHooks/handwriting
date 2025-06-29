from lxml import etree

def arrange_svg(svg_file, canvas_size, position, scale_factor=1.0):
    # Load the SVG file
    tree = etree.parse(svg_file)
    root = tree.getroot()

    # Create a new SVG root element
    new_root = etree.Element(root.tag, attrib=root.attrib, nsmap=root.nsmap)

    # Adjust position
    x, y = position

    # Iterate through each child element in the SVG root
    for child in root:
        # If the child is a path element, apply translation and scaling
        if child.tag.endswith('path'):
            # Parse the 'd' attribute to get path data
            path_data = child.attrib['d']
            # Update the coordinates by applying translation and scaling
            updated_path_data = ' '.join([command if not command.replace('.', '').isdigit() else str(float(command) * scale_factor + x) for command in path_data.split()])
            # Create a new path element with the updated path data
            new_child = etree.Element(child.tag, attrib={'d': updated_path_data}, nsmap=root.nsmap)
        else:
            # For other elements, copy them directly
            new_child = etree.Element(child.tag, attrib=child.attrib, nsmap=root.nsmap)
        # Append the new child to the new SVG root
        new_root.append(new_child)

    # Create a new tree with the modified SVG root
    new_tree = etree.ElementTree(new_root)
    # Write the new SVG tree to a file
    new_tree.write('arranged_output.svg', pretty_print=True)

if __name__ == "__main__":
    # SVG file
    svg_file = 'generated_0.svg'

    # Define the canvas size
    canvas_width = 1500
    canvas_height = 1900
    canvas_size = (canvas_width, canvas_height)

    # Define position for the SVG file on the canvas
    position = (10, 10)

    # Arrange SVG on the canvas using lxml
    arrange_svg(svg_file, canvas_size, position)
