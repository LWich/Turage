from sqlalchemy import text


def test_get_jails(database_setup, client):
    database_setup[0].execute(text('INSERT INTO jails (name, image) VALUES (\'turaga\', \'\')'))
    database_setup[0].commit()
    response = client.get('/jails/')
    assert response.status_code == 200
    assert response.json()[0]['name'] == 'turaga'

def test_take_loupe(database_setup, client):
   database_setup[0].execute(text('INSERT INTO jails (id, name, image) VALUES (1, \'turaga\', \'\')'))
   database_setup[0].commit()
   client.cookies.set('access_token', database_setup[1])
   response = client.post('/jails/1', json={'loupe_id': 1})
   assert response.status_code == 200, database_setup[1]
   