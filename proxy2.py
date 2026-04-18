"""
这里以购买讯代理后的API来进行
http://www.xdaili.cn/
"""

import requests
import json
from proxy.redis_proxy import RedisClient


class Crawler_proxies:
    def __init__(self):
        self.redis = RedisClient()

    def crawl_xdaili(self):
        """
        获取讯代理
        :return: 调用把代理加入redis库
        """
        url = ''  # 用订单号生成的API
        html = requests.get(url=url).content
        if html:
            result = json.loads(html)
            proxies = result.get('RESULT')
            for proxy in proxies:
                proxy = proxy.get('ip')+':'+proxy.get('port')
                return self.add_redis(proxy)

    def add_redis(self, proxy):
        """
        通过上面的调用把获取的proxy加进redis
        :param proxy: 代理
        :return: None
        """
        if proxy:
            self.redis.add(proxy)




