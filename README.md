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

### Получение кода для авторизации
Обзательно должень быть задан режим DEBUG:1 в docker-compose.yaml
**Нужно скопировать код из url**
[VK Auth](https://oauth.vk.com/authorize?client_id=51926277&redirect_uri=https://oauth.vk.com/blank.html&display=page&response_type=code&v=5.131&scope=65538)


### Сделать dump базы данных
```
docker exec -t postgres_container pg_dump -U postgres turaja > dump_file.sql
```

### Загрузить dump
```
cat dump_file.sql | docker exec -i postgres_container psql -U postgres turaja
```