FROM tensorflow/tensorflow:2.12.0

WORKDIR /app

COPY requirements.txt .
RUN apt-get update \
  && apt-get install -y --no-install-recommends \
       build-essential \
       ffmpeg \
       libsm6 \
       libxext6 \
  && rm -rf /var/lib/apt/lists/* \
  && pip install --no-cache-dir -r requirements.txt

COPY . .

# Bake in the model folder exactly as-is
COPY handwriting_synthesis/model /app/handwriting_synthesis/model

# Tell the code where to find it
ENV MODEL_DIR=/app/handwriting_synthesis/model \
    PREDICTION_DIR=/app/handwriting_synthesis/prediction

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
