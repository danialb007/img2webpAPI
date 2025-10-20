# Use a lightweight Python base image
FROM python:3.11.6-slim

# Set the working directory in the container
WORKDIR /app

# Install libwebp-dev for the cwebp command
RUN apt-get update && apt-get install -y libwebp-dev && rm -rf /var/lib/apt/lists/*

# Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Make the img2webp script executable
RUN chmod +x ./img2webp

# Expose the port the app runs on
EXPOSE 5000

# Run the application using gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]