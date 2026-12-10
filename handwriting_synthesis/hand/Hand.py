import logging
import os
import numpy as np
from handwriting_synthesis import drawing
from handwriting_synthesis.config import prediction_path, checkpoint_path, style_path
from handwriting_synthesis.hand._draw import _draw
from handwriting_synthesis.rnn import RNN

class Hand(object):
    def __init__(self):
        os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
        self.nn = RNN(
            log_dir='logs',
            checkpoint_dir=checkpoint_path,
            prediction_dir=prediction_path,
            learning_rates=[.00001, .000005, .000002],
            batch_sizes=[32, 64, 64],
            patiences=[150000, 10000, 5000],
            beta1_decays=[.9, .9, .9],
            validation_batch_size=64,
            optimizer='rms',
            num_training_steps=100000,
            warm_start_init_step=179000,
            regularization_constant=0.0,
            keep_prob=1.0,
            enable_parameter_averaging=False,
            min_steps_to_checkpoint=2000,
            log_interval=20,
            logging_level=logging.CRITICAL,
            grad_clip=10,
            lstm_size=400,
            output_mixture_components=20,
            attention_mixture_components=10
        )
        self.nn.restore()
        
    def write(self, filename, lines, biases=None, styles=None, stroke_colors=None, stroke_widths=None):
        # Initialize the RNN if not initialized
        if self.nn is None:
            self.nn = self._initialize_rnn()

        valid_char_set = set(drawing.alphabet)
        
        for line_num, line in enumerate(lines):
            if len(line) > 999:
                raise ValueError(
                    (
                        "Each line must be at most 75 characters. "
                        "Line {} contains {}"
                    ).format(line_num, len(line))
                )

            for char in line:
                if char not in valid_char_set:
                    raise ValueError(
                        (
                            "Invalid character {} detected in line {}. "
                            "Valid character set is {}"
                        ).format(char, line_num, valid_char_set)
                    )

        strokes = []
        for chunk_lines in self._chunk_list(lines, chunk_size=10):  # Change the chunk size as needed
            chunk_strokes = self._sample(chunk_lines, biases=biases, styles=styles)
            strokes.extend(chunk_strokes)
        
        _draw(strokes, lines, filename, stroke_colors=stroke_colors, stroke_widths=stroke_widths)

    def _sample(self, lines, biases=None, styles=None):
        num_samples = len(lines)
        
        longest_line = max(len(line) for line in lines)
        max_tsteps = 800000 * longest_line
        steps_per_char = os.environ.get('HANDWRITING_STEPS_PER_CHAR')
        if steps_per_char:
            max_tsteps = min(max_tsteps, 120 + max(1, int(steps_per_char)) * longest_line)
        biases = biases if biases is not None else [0.5] * num_samples

        x_prime = np.zeros([num_samples, 1400, 3])
        x_prime_len = np.zeros([num_samples])
        chars = np.zeros([num_samples, 140])
        chars_len = np.zeros([num_samples])

        if styles is not None:
            for i, (cs, style) in enumerate(zip(lines, styles)):
                x_p = np.load(f"{style_path}/style-{style}-strokes.npy")
                c_p = np.load(f"{style_path}/style-{style}-chars.npy").tostring().decode('utf-8')

                c_p = str(c_p) + " " + cs
                c_p = drawing.encode_ascii(c_p)
                c_p = np.array(c_p)

                x_prime[i, :len(x_p), :] = x_p
                x_prime_len[i] = len(x_p)
                chars[i, :len(c_p)] = c_p
                chars_len[i] = len(c_p)

        else:
            for i in range(num_samples):
                encoded = drawing.encode_ascii(lines[i])
                chars[i, :len(encoded)] = encoded
                chars_len[i] = len(encoded)

        [samples] = self.nn.session.run(
            [self.nn.sampled_sequence],
            feed_dict={
                self.nn.prime: styles is not None,
                self.nn.x_prime: x_prime,
                self.nn.x_prime_len: x_prime_len,
                self.nn.num_samples: num_samples,
                self.nn.sample_tsteps: max_tsteps,
                self.nn.c: chars,
                self.nn.c_len: chars_len,
                self.nn.bias: biases
                
            }
        )
        samples = [sample[~np.all(sample == 0.0, axis=1)] for sample in samples]
        return samples
    
    def _chunk_list(self, lst, chunk_size):
        """Yield successive n-sized chunks from lst."""
        for i in range(0, len(lst), chunk_size):
            yield lst[i:i + chunk_size]
