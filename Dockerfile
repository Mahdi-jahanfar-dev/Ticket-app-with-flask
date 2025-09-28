# python instance
FROM python:3.11-slim

# choosing work directory
WORKDIR /app

# copy requirements.txt to app
COPY requirements.txt .
# installing requirements
RUN pip install --no-cache-dir -r requirements.txt

# copy . to app
COPY . .

# for database dependency
COPY wait-for-it.sh /wait-for-it.sh
RUN chmod +x /wait-for-it.sh

# project command
CMD ["python", "app.py"]
