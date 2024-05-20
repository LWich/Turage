# Тюряга

### Развертывание:
Заполнить .env (пример ниже)
```console
foo@bar:~$ docker compose build
foo@bar:~$ docker compose up
```

### Пример файла .env:
```
DB_USER=postgres
DB_NAME=postgres
DB_PASSWORD=12345678
SECRET_KEY=9b764b43b19b9150cb1c32a2d8eac039b7daf25bd4d6b858ea9a3a0afc31f28d
HASH_SALT=a13e005a673fe5d8af87cc48ef21ad98e2dbaad902a5e41b296584ce1aefed12
CLIENT_SECRET=vt35W9YjB71wdQYTjEkn
```