"""
代理检测
从Redis里取出已储存的代理并调用, 看是否能使用 (请求成功)
代理请求成功将设置100分, 代理不可用将-1分, 如需要有效代理只需要获取高分的
"""
import asyncio
from aiohttp import ClientError, ClientConnectorError
from asyncio.exceptions import TimeoutError
from proxy.redis_proxy import RedisClient
import aiohttp
import time

VALID_STATUS_CODE = [200]
TEST_URL = 'http://www.baidu.com'
BATCH_TEST_SIZE = 100


class Tester(object):
    def __init__(self):
        self.redis = RedisClient()

    async def test_single_proxy(self, proxy):
        """
        测试单个代理
        :param proxy: 单个代理
        :return: None
        """
        conn = aiohttp.TCPConnector(verify_ssl=False)
        async with aiohttp.ClientSession(connector=conn) as session:
            try:
                if isinstance(proxy, bytes):
                    proxy = proxy.decode('utf-8')
                real_proxy = 'http://'+proxy
                print('testing proxy...', proxy)
                async with session.get(url=TEST_URL, proxy=real_proxy, timeout=15) as response:
                    if response.status in VALID_STATUS_CODE:
                        print('proxy available', proxy)
                        self.redis.max(proxy)
                    else:
                        print('request status code unavailable', proxy)
                        self.redis.decrease(proxy)
            except (ClientError, ClientConnectorError, TimeoutError, AttributeError):
                print('proxy request fail', proxy)
                self.redis.decrease(proxy)

    def run(self):
        """
        测试主函数
        :return: None
        """
        print('-----------testing start-----------')
        try:
            proxies = self.redis.all()
            loop = asyncio.get_event_loop()
            # 批量测试
            for i in range(0, len(proxies), BATCH_TEST_SIZE):  # 0, 100, 200, 300...
                test_proxies = proxies[i:i + BATCH_TEST_SIZE]  # exp: proxies[0:100] \ proxies[100:200] \ proxies[200:300] \ ...
                tasks = [self.test_single_proxy(proxy) for proxy in test_proxies]
                loop.run_until_complete(asyncio.wait(tasks))
                time.sleep(5)

        except Exception as e:
            print('error occur while testing', e.args)


Tester().run()
