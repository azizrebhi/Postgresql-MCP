# Use official Python image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Copy project files
COPY . /app

# Optional: Increase pip timeout and retry to handle slow networks
RUN pip install --upgrade pip \
    --trusted-host pypi.org \
    --trusted-host pypi.python.org \
    --trusted-host files.pythonhosted.org \
    --default-timeout=100 \
    --retries=10

RUN pip install -r requirements.txt \
    --trusted-host pypi.org \
    --trusted-host pypi.python.org \
    --trusted-host files.pythonhosted.org \
    --default-timeout=100 \
    --retries=10

# Expose the port MCP uses (adjust if needed)
EXPOSE 8000

# Default command to run your MCP server
CMD ["python", "nlp_sql_server.py"]
