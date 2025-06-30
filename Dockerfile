FROM tensorflow/tensorflow:2.12.0

# 1. Set working directory
WORKDIR /app

# 2. Install OS deps & Python requirements
COPY requirements.txt .
RUN apt-get update \
  && apt-get install -y --no-install-recommends \
       build-essential \
       ffmpeg \
       libsm6 \
       libxext6 \
  && rm -rf /var/lib/apt/lists/* \
  && pip install --no-cache-dir -r requirements.txt

# 3. Copy in your code
COPY . .

# 4. Bake in the model dir (again, if you prefer explicit)
COPY handwriting_synthesis/model /app/handwriting_synthesis/model

# 5. Point your app at the model
ENV MODEL_DIR=/app/handwriting_synthesis/model \
    PREDICTION_DIR=/app/handwriting_synthesis/prediction \
    # default port if none provided
    PORT=8000

# 6. Let Docker/Heroku know we listen here (static value is OK)
EXPOSE 8000

# 7. Launch Uvicorn, binding to $PORT at runtime
#    (shell form so $PORT expands)
CMD uvicorn main:app --host 0.0.0.0 --port $PORT
