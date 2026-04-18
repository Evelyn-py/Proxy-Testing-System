"""
这里聚集获取代理的途径
一并调用函数, 不用一个一个run
"""

from proxy import proxy1
from proxy import proxy3

if __name__ == '__main__':
    print('------获取器开始------')
    proxy1.get_proxies()
    proxy3.get_proxies()  # typically all proxies unable to use
    print('------获取器关闭------')