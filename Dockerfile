FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY app.py .
COPY .streamlit/ ./.streamlit/
COPY data/ ./data/

# Create volume mount point for persistent data (important for Render etc.)
VOLUME /app/data

EXPOSE 8501

# Run Streamlit (PORT is provided by Render at runtime)
CMD ["sh", "-c", "streamlit run app.py --server.port=${PORT:-8501} --server.address=0.0.0.0 --server.headless=true --browser.gatherUsageStats=false"]