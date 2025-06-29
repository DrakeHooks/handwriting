# Use the official TF CPU image (2.12.x matches your version)
FROM tensorflow/tensorflow:2.12.0-slim

# Set working dir
WORKDIR /app

# Copy and install Python deps (minus tensorflow)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy your app code and static assets
COPY . .

# Expose the port Heroku uses
ENV PORT=8000
EXPOSE 8000

# Start your FastAPI app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
