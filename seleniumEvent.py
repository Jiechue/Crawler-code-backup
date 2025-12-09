from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from bs4 import BeautifulSoup

chrome_driver_path = "D:/chromedriver-win64/chromedriver.exe"  # 替换为实际路径
service = Service(chrome_driver_path)

# 设置浏览器驱动
driver = webdriver.Chrome(service=service)

# 打开网页
driver.get("https://www.cic.hk/eng/main/aboutcic/news_and_updates/events_calendar/event-903.html")

# 获取网页标题
print("Page Title:", driver.title)

# 查找元素并获取文本
element = driver.find_element(By.TAG_NAME, "h1")
print("H1 Text:", element.text)

# 关闭浏览器
driver.quit()