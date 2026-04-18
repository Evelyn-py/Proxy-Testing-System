"""
Redis
利用Redis的有序集合 (有分数的) 来储存代理ip
只是Redis的调用
"""

import redis
from random import choice
from redis.exceptions import NoScriptError

MAX_SCORE = 100
MIN_SCORE = 0
INITIAL_SCORE = 10
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
REDIS_KEY = 'proxies'


class RedisClient(object):
    def __init__(self, host=REDIS_HOST, port=REDIS_PORT):
        """
        初始化
        :param host: Redis 地址
        :param port: Redis 端口
        """
        self.db = redis.StrictRedis(host=host, port=port)

    def add(self, proxy, score=INITIAL_SCORE):
        """
        添加代理, 设置分数为刚开始
        :param proxy: 代理
        :param score: 分数
        :return: 添加结束
        """
        if not self.db.zscore(REDIS_KEY, proxy):  # 判断是否存在, 如没有是不会返回分数
            redis_dict = {proxy: score}  # redis needed {member:score}, pass as dict
            return self.db.zadd(REDIS_KEY, redis_dict)

    def random(self):
        """
        随机获取有效代理, 现尝试获取高分数代理, 如果最高分数不存在, 则按照排名获取, 否则异常
        :return: 随即代理
        """
        result = self.db.zrangebyscore(REDIS_KEY, MAX_SCORE, MAX_SCORE)
        if len(result):
            return choice(result)
        else:
            result = self.db.zrevrange(REDIS_KEY, 0, 100)
            if len(result):
                return choice(result)
            else:
                raise NoScriptError

    def decrease(self, proxy):
        """
        代理分数-1, 分数小于最小值将会被删除
        :param proxy: 代理
        :return: 修改后的代理分数
        """
        score = self.db.zscore(REDIS_KEY, proxy)  # 获取原始分数
        if score and score > MIN_SCORE:  # 是否大过最小值
            print('proxy', proxy, 'mark:', score, '-1')
            return self.db.zincrby(REDIS_KEY, -1, proxy)  # key, increment, member
        else:  # 低过最小值, 即=-1
            print('proxy', proxy, 'mark:', score, 'remove')
            return self.db.zrem(REDIS_KEY, proxy)

    def exists(self, proxy):
        """
        判断是否存在
        :param proxy: 代理
        :return: 是否存在
        """
        return not self.db.zscore(REDIS_KEY, proxy) == None  # 如提取不到分数则是None, 不存在

    def max(self, proxy):
        """
        将分数设置为最高分 MAX_SCORE, 由于可以发送请求并成功返回 200
        :param proxy: 代理
        :return: 设置结束
        """
        redis_dict = {proxy: MAX_SCORE}
        print('proxy', proxy, 'available, set as', MAX_SCORE)
        return self.db.zadd(REDIS_KEY, redis_dict)

    def count(self):
        """
        获取代理有的数量
        :return: 数量
        """
        return self.db.zcard(REDIS_KEY)

    def all(self):
        """
        获取全部代理, 由最小值到最大值向下排序
        :return: 全部代理列表
        """
        return self.db.zrangebyscore(REDIS_KEY, MIN_SCORE, MAX_SCORE)