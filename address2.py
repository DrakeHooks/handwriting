import os
import numpy as np
from handwriting_synthesis import Hand


address2 = ["Wilmington, 28412"]


if __name__ == '__main__':
    hand = Hand()

    # demo number 1 - fixed bias, fixed style
    lines = address2
    biases = [500 for i in lines]
    stroke_colors = ['black', 'black', 'black', 'black', 'black', 'black', 'black', 'black', 'black', 'black']
    stroke_widths = [1,1,1,1,1,1,1,1,1,1]
    styles = None
    generated_lines = []
    for line in lines:
        generated_line = []
        for i in range(0, len(line), 1):
            partial_line = line[i:i+1]
            generated_word = hand._sample([partial_line])[0]
            generated_line.extend(generated_word)
        generated_lines.append(generated_line)

    
    hand.write(
        filename='C:/Users/fishh/Downloads/handwriting-synthesis-master (3)/handwriting-synthesis-master/img/address2.svg',
        lines=lines,
        biases=biases,
        styles=styles,
        stroke_colors=stroke_colors,
        stroke_widths=stroke_widths
    )

        # Read the generated SVG content
    with open(address2, 'r') as svg_file:
        svg_content = svg_file.read()

    # Remove the SVG file
    def remove_svg_file(svg_filename):
        os.remove(svg_filename)

        with open(svg_filename, 'r') as svg_file:
            svg_content = svg_file.read()

        return svg_content


if __name__ == '__main__':
    # If this script is run directly, generate the sequence for address2 and print the SVG content
    address2_svg_content = address2()
    print(address2_svg_content)