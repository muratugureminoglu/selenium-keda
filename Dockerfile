FROM selenium/standalone-chromium

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY publisher.py /app/publisher.py
WORKDIR /app

CMD ["python", "publisher.py", "headless"]
