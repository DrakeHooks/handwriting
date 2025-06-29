import numpy as np
from handwriting_synthesis import Hand

code2 = ["John Drake Hooks"]
fullName = ["605 John D Barry Dr."]
username = ["Wilmington, NC 28412"]
address = ["Stake Cash Credits"] 


if __name__ == '__main__':
    hand = Hand()

    # demo number 1 - fixed bias, fixed style
    lines = code2 + fullName + username + address 
    biases = [590 for i in lines]
    stroke_colors = ['black', 'black', 'black', 'black', 'black', 'black', 'black', 'black', 'black', 'black']
    stroke_widths = [2,2,2,2,2,2,2,2,2,2]
    styles = None
    generated_lines = []
    for line in lines:
        generated_line = []
        for i in range(0, len(line), 1):
            partial_line = line[i:i+1]
            generated_word = hand._sample([partial_line])[0]
            generated_line.extend(generated_word)
        generated_lines.append(generated_line)

    # Write the generated combined output
    hand.write(
        filename='C:/Users/fishh/Downloads/handwriting-synthesis-master (3)/handwriting-synthesis-master/img/all_star.svg',
        lines=lines,
        biases=biases,
        styles=styles,
        stroke_colors=stroke_colors,
        stroke_widths=stroke_widths
    )