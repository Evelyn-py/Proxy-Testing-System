"""
接口模块
Flask实现
只要请求接口就可以得到随机一个代理, 别人需要代理时用到时不需要redis的用户名等等
"""

from flask import Flask, g
from proxy.redis_proxy import RedisClient

__all__ = ['app']
app = Flask(__name__)


def get_conn():
    if not hasattr(g, 'redis'):
        g.redis = RedisClient()
    return g.redis


@app.route('/')
def index():
    html = '<h1 style="font-family:Georgia, Verdana, sans-serif; color=black"> Welcome to <mark style="background-color:#FF9999;"> MOLLY\'S </mark> Proxy Pool System </h1>'
    return html


@app.route('/random')
def get_proxy():
    """
    获取随机可用代理
    :return: 随机代理
    """
    conn = get_conn()
    return conn.random()


@app.route('/count')
def get_counts():
    """
    获取代理在代理池里的数量
    :return: 代理池总量
    """
    conn = get_conn()
    return str(conn.count())


if __name__ == '__main__':
    app.run()