from handwriting_synthesis import Hand

lines = ["John Drake Hooks",
         "drakemane",
         "fishhooks70 gmail.com"]

if __name__ == '__main__':
    hand = Hand()

    # demo number 1 - fixed bias, fixed style
    lines = lines
    biases = [390 for i in lines]
    stroke_colors = ['black', 'black', 'black', 'black', 'black', 'black', 'black', 'black', 'black', 'black', 'black', 'black']
    stroke_widths = [1,1,1,1,1,1,1,1,1,1,1,1]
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
        filename='C:/Users/fishh/Downloads/handwriting-synthesis-master (3)/handwriting-synthesis-master/img/sex.svg',
        lines=lines,
        biases=biases,
        styles=styles,
        stroke_colors=stroke_colors,
        stroke_widths=stroke_widths
    )