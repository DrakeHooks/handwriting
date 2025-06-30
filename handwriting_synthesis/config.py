import os

# 1) Where this file lives
ROOT_DIR = os.path.abspath(os.path.dirname(__file__))

# 2) Where the baked-in model lives (with subfolders: checkpoint/, data/, style/)
MODEL_DIR = os.environ.get('MODEL_DIR', os.path.join(ROOT_DIR, 'model'))

# 3) Data paths (inside MODEL_DIR/data/)
data_path            = os.path.join(MODEL_DIR, 'data')
processed_data_path  = os.path.join(data_path,  'processed')
raw_data_path        = os.path.join(data_path,  'raw')
ascii_data_path      = os.path.join(raw_data_path, 'ascii')

# 4) Checkpoint & style
checkpoint_path = os.environ.get('CHECKPOINT_PATH', os.path.join(MODEL_DIR, 'checkpoint'))
style_path      = os.environ.get('STYLE_PATH',      os.path.join(MODEL_DIR, 'style'))

# 5) Where to write your predictions
PREDICTION_DIR = os.environ.get('PREDICTION_DIR', os.path.join(ROOT_DIR, 'prediction'))
os.makedirs(PREDICTION_DIR, exist_ok=True)

# Expose the two names your code already expects:
prediction_path = PREDICTION_DIR
