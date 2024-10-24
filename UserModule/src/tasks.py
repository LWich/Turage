import os
import json
from random import randint
from datetime import datetime, time

from celery import Celery
from celery.schedules import crontab
import psycopg2


def get_redis_url() -> str:
    port = os.getenv('REDIS_PORT')
    host = os.getenv('REDIS_HOST')
    return f'redis://{host}:{port}/0'

celery = Celery(__name__)
celery.conf.broker_url = get_redis_url()


@celery.task
def update_resources():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )

    cur = conn.cursor()

    cur.execute('''
    UPDATE resources SET makeshift=makeshift+100, knife=knife+100,
    soap=soap+100, poison=poison+100 WHERE user_id IN 
    (SELECT users.id FROM users
    INNER JOIN jail_loupes ON users.id = jail_loupes.user_id
    WHERE jail_loupes.jail_id IN (
        SELECT DISTINCT jail_id
        FROM jail_loupes
    )
    ORDER BY (jail_loupes.amount_1 + jail_loupes.amount_2 + 
    jail_loupes.amount_3 + jail_loupes.amount_4 + jail_loupes.amount_5 + 
    jail_loupes.amount_6 + jail_loupes.hodki * 20 * 6) DESC
    LIMIT 6)
    ''')

    conn.commit()
    conn.close()


@celery.task
def get_rewards_for_top():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )

    cur = conn.cursor()

    cur.execute('''WITH cte AS (
                        SELECT id FROM users
                        ORDER BY total_damage DESC 
                        LIMIT 10
                    ),
                    updated_users_resources AS (
                        UPDATE resources SET soap=soap+(SELECT soap FROM rewards LIMIT 1) FROM cte WHERE user_id=cte.id
                    )
                    UPDATE users SET knife_damage=knife_damage+(SELECT damage FROM rewards LIMIT 1), 
                    poison_damage=poison_damage+(SELECT damage FROM rewards LIMIT 1), makeshift_damage= makeshift_damage+(SELECT damage FROM rewards LIMIT 1)
                    FROM cte
                    WHERE users.id=cte.id;''')
    cur.execute('''WITH cte AS (
                        SELECT id FROM users
                        ORDER BY total_spend_energy DESC 
                        LIMIT 10
                    ),
                    updated_users_resources AS (
                        UPDATE resources SET soap=soap+(SELECT soap FROM rewards LIMIT 1) FROM cte WHERE user_id=cte.id
                    )
                    UPDATE users SET knife_damage=knife_damage+(SELECT damage FROM rewards LIMIT 1), 
                    poison_damage=poison_damage+(SELECT damage FROM rewards LIMIT 1), makeshift_damage= makeshift_damage+(SELECT damage FROM rewards LIMIT 1)
                    FROM cte
                    WHERE users.id=cte.id;''')
    cur.execute('UPDATE users SET total_damage=0, total_spend_energy=0')

    cur.close()
    conn.commit()


@celery.task 
def generate_jail_id():
    with open('data/data.json', 'r') as f:
        data = json.load(f)

    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )

    cur = conn.cursor()
    cur.execute('''
    UPDATE users SET has_zapret=false, zapret_type=0, take_zapret=NULL;
    ''')
    conn.commit()
    conn.close()

    jail_id = randint(1, 9)

    data['zapret']['jail_id'] = jail_id

    with open('data/data.json', 'w') as f:
        json.dump(data, f)


@celery.task 
def add_energy():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )

    cur = conn.cursor()

    cur.execute('UPDATE resources SET energy=CASE WHEN energy + 1 < max_energy THEN energy + 1 ELSE energy END')

    cur.close()
    conn.commit()

    
@celery.task 
def update_quests():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )

    cur = conn.cursor()

    cur.execute('SELECT id, date FROM quests')
    quests = cur.fetchall()
    for quest in quests:
        date = datetime.combine(quest[1], time(hour=0, minute=0, second=0))   
        if (datetime.today() - date).days >= 1:
            cur.execute('UPDATE quests SET date=date+ INTERVAL \'1 month\' WHERE id={0}' \
                        .format(quest[0]))
    conn.commit()
    conn.close()


@celery.task 
def update_users_tasks():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )

    cur = conn.cursor()
    
    cur.execute('SELECT id, quest FROM users')
    users = cur.fetchall()
    for user in users:
        id = user[0]
        quest = json.loads(user[1])
        quest['amount'] = 0
        quest_text = json.dumps(quest)
        cur.execute(f'UPDATE users SET quest=\'{quest_text}\' WHERE id={id}')
    cur.close()
    conn.commit()


@celery.task 
def clear_quest():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )

    cur = conn.cursor()
    cur.execute('''UPDATE users SET quest='{"total": 0, "amount": 0, "completed_days": [], "already_taked": []}';''')
    conn.commit()
    conn.close()


@celery.task 
def clear_interaction():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )

    cur = conn.cursor()
    cur.execute('''UPDATE users SET interaction='[]';''')
    conn.commit()
    conn.close()


@celery.task
def start_shodnyak_event():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )

    cur = conn.cursor()
    cur.execute("UPDATE users SET take_shod_reward=FALSE;")
    cur.execute("UPDATE brigades_and_tasks SET done=FALSE, user_id=NULL;")
    cur.execute(f"UPDATE shod_event SET start_date='{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}', awards_gathering=FALSE;")
    conn.commit()
    conn.close()


@celery.task
def set_awards_gathering():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )
    cur = conn.cursor()
    cur.execute("UPDATE shod_event SET awards_gathering=TRUE;")
    conn.commit()
    conn.close()


@celery.task
def clear_limit_attacks():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=5432,
        dbname=os.environ.get('DB_NAME')
    )

    cur = conn.cursor()
    cur.execute('UPDATE bosses_users SET boss_limit=u.max_limit FROM users u WHERE bosses_users.user_id = u.id')
    conn.commit()
    conn.close()


@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(crontab(day_of_week=1, minute=0, hour=0),
                             get_rewards_for_top.s(),
                             name='get rewards every week for top users')
    sender.add_periodic_task(crontab(day_of_week=1, minute=0, hour=0), 
                             update_resources.s(), 
                             name='get rewards every week')
    sender.add_periodic_task(crontab(minute=0, hour=0),
                             generate_jail_id.s(),
                             name='update jail_id for zapret every day')
    sender.add_periodic_task(crontab(minute=0, hour=0),
                             update_quests.s(),
                             name='update quest every day')
    sender.add_periodic_task(crontab(minute=0, hour=0),
                             clear_limit_attacks.s(),
                             name='add limits of attacks')
    sender.add_periodic_task(crontab(minute=0, hour=0),
                             update_users_tasks.s(),
                             name='update users quest every day')
    sender.add_periodic_task(crontab(minute=0, hour=0),
                             clear_interaction.s(),
                             name='clear interactions')
    sender.add_periodic_task(180.0,
                             add_energy.s(),
                             name='add energy')
    sender.add_periodic_task(
        crontab(day_of_month=1, minute=0, hour=0),
        clear_quest.s(),
        name='clear quest every month'
    )
    sender.add_periodic_task(
        crontab(day_of_week='mon', minute=0, hour=0),
        start_shodnyak_event.s(),
        name='restart the shodnyak event'
    )
    sender.add_periodic_task(
        crontab(day_of_week='sun', minute=0, hour=0),
        set_awards_gathering.s(),
        name='start of the awards gathering'
    )
    