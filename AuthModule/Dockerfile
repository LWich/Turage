FROM python:3.12.3

WORKDIR /app/AuthModule

COPY . .

RUN pip install --no-cache-dir -r requirements.txt 

CMD ["python", "src/main.py"]