"""
获取 http://www.xiladaili.com/ 的代理
"""

from selenium.webdriver import Chrome
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from lxml import etree
from proxy.redis_proxy import RedisClient


class Proxy:
    def __init__(self):
        chrome_option = Options()
        chrome_option.add_argument('--headless')
        self.browser = Chrome(options=chrome_option)
        self.wait = WebDriverWait(self.browser, 15)
        self.redis = RedisClient()

    def get_html(self, url):
        """
        使用selenium获取网页源码
        :param url: url
        :return: 提取 proxy
        """
        self.browser.get(url)
        self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, 'fl-table')))
        html = self.browser.find_element_by_css_selector('div#scroll:nth-child(1) table.fl-table').get_attribute('innerHTML')
        if html:
            return self.extract(html)

    def extract(self, html):
        """
        提取 ip
        :param html: 网页源码
        :return: None
        """
        html = etree.HTML(html)
        for tr in html.xpath('//tbody/tr'):
            proxy = tr.xpath('./td[1]//text()')[0]
            self.add_redis(proxy)

    def add_redis(self, proxy):
        """
        存入redis数据库
        :param proxy:
        :return:
        """
        if proxy:
            self.redis.add(proxy)


def get_proxies():
    print('P3 开始获取西拉代理')
    url = 'http://www.xiladaili.com/'
    Proxy().get_html(url)