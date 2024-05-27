import pytest

import os 
from dotenv import load_dotenv

from fastapi.testclient import TestClient

from sqlalchemy import ( create_engine, text )
from yoyo import ( get_backend, read_migrations )

import main
import utils.token as token


@pytest.fixture(scope='module')
def client():
    client = TestClient(main.app)
    yield client
    client.close()

@pytest.fixture(scope='session', autouse=True)
def load_env_vars():
    """Load environment variables from the .env file."""
    env_file = os.path.join(os.path.dirname(__file__), '..', '..', '..', '.env.dev')
    load_dotenv(env_file)

@pytest.fixture(scope='function')
def database_setup(request):
    url = f'postgresql://{os.getenv('DB_USER')}:' + \
          f'{os.getenv('DB_PASSWORD')}@' + \
          f'localhost/test'
    engine = create_engine(url)
    connection = engine.connect()
    
    backend = get_backend(url)
    migrations = read_migrations(os.path.join(os.path.dirname(__file__), '..', '..', 'migrations'))

    with backend.lock():
        backend.apply_migrations(backend.to_apply(migrations))

    connection.execute(text('INSERT INTO users VALUES (1, \'test\', \'test\', \'\')'))
    connection.execute(text('INSERT INTO resources (user_id, energy, soap) VALUES (1, 1000000, 100000)'))
    
    yield (connection, token.encode_token(1))

    connection.close()

    sorted_migrations = sorted(migrations, key=lambda x: x.id, reverse=True)
    backend.rollback_migrations(sorted_migrations)
