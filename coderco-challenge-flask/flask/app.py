#app.py 

from flask import Flask 
import redis
import os

redis_database = os.getenv('REDIS_HOST')
redis_database_port = int(os.getenv('REDIS_PORT'))

app = Flask(__name__)

#Connect to redis
cache = redis.Redis(host=redis_database, port=redis_database_port)

@app.route('/')
def hello_user():
    return f'Hello User!'

@app.route('/count')
def count_visit():
    #Increments and displays a visit count stored in Redis
    visits = cache.incr('visits')
    return f'This webpage has been accessed {visits} time(s)'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)


 
