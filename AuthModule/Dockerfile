FROM python:3.12.3

WORKDIR /app/AuthModule

COPY /AuthModule/requirements.txt /app/AuthModule
RUN pip install --no-cache-dir -r requirements.txt 

COPY . .

CMD ["python", "src/main.py"]