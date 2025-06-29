# Dockerfile

# 1) Base image with matching TF runtime
FROM tensorflow/tensorflow:2.19.0

WORKDIR /app

# 2) Install Python-only deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3) Copy all your code + model folder (under the package)
COPY . .

# 4) Expose and run
ENV PORT=8000
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
