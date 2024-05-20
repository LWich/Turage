FROM python:3.12.3

WORKDIR /app/UserModule

COPY /UserModule/requirements.txt /app/UserModule
RUN pip install --no-cache-dir -r requirements.txt 

COPY . .

CMD ["python", "src/main.py"]