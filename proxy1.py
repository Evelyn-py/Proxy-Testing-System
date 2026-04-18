"""
爬取 http://free-proxy.cz/zh/proxylist/country/CN/http/ping/all/ 的代理
"""

import random
import time
from selenium.webdriver import Chrome
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import re
from lxml import etree
from proxy.redis_proxy import RedisClient


class Proxy:
    def __init__(self):
        self.redis = RedisClient()
        chrome_option = Options()
        chrome_option.add_argument('--headless')
        self.browser = Chrome(options=chrome_option)
        self.wait = WebDriverWait(self.browser, 15)

    def get_html(self, url):
        """
        使用 selenium 获取网页源码
        :param url: 下面自己改变
        :return: 提取 html
        """
        self.browser.get(url)
        self.wait.until(EC.presence_of_element_located((By.ID, 'proxy_list')))
        html = self.browser.find_element_by_css_selector('table#proxy_list').get_attribute('innerHTML')
        if html:
            return self.extract(html)
        return self.browser.quit()

    def extract(self, html):
        """
        提取 ip 和 port
        :param html: 网页源码
        :return: None
        """
        html = etree.HTML(html)
        ip_list = []
        for tr in html.xpath('//tbody'):
            ips = tr.xpath('.//td[1]//text()')
            for ip in ips:
                ip = re.search('\d+\.\d+\.\d+\.\d+', ip)
                if ip is not None:
                    ip = ip.group()
                    ip_list.append(ip)
            ports = tr.xpath('.//td[2]//text()')
            if len(ip_list) == len(ports):
                for i in range(len(ip_list)):
                    proxy = ip_list[i]+':'+ports[i]
                    self.add_redis(proxy)

    def add_redis(self, proxy):
        """
        通过调用 RedisClient 来把代理存放进 redis库
        :param proxy: 代理
        :return: None
        """
        if proxy:
            self.redis.add(proxy)


def get_proxies():
    url = 'http://free-proxy.cz/zh/proxylist/country/CN/http/ping/all/{}'
    for page in range(1, 6):
        print('P1 爬取页数', page)
        url = url.format(page)
        Proxy().get_html(url)
        time.sleep(random.randint(5, 8))
