import time
import base64
import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path

# Set up retry strategy
retry_strategy = Retry(
    total=3,  # Number of retries
    backoff_factor=1,  # Wait time between retries: {backoff factor} * (2 ** {retry number})
    status_forcelist=[429, 500, 502, 503, 504],  # Retry on these status codes
    allowed_methods=["HEAD", "GET", "OPTIONS"]  # Retry for these HTTP methods
)
adapter = HTTPAdapter(max_retries=retry_strategy)
http = requests.Session()
http.mount("https://", adapter)
http.mount("http://", adapter)

domainUrl = 'https://www.cic.hk/eng/main/aboutcic/leadership/ChairmanBlog/'
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/108.0.0.0 Safari/537.36"
}
data = []
title = []
date = []
ids = []
url = []
thumbnail = []
response = http.get(url=domainUrl, headers=headers)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")
for item in soup.find_all("a", {"class": "btn_blog_listing"}):
    dateItem = item.find("div", {"class": "btn_blog_listing_date"})
    titleItem = item.find("div", {"class": "btn_blog_listing_name"})
    title.append(titleItem.text)
    date.append(dateItem.text)
    dateArray = dateItem.text.split(".")
    year = dateArray[2]
    ids.append("chairman-blog-" + dateArray[2] + dateArray[1] + dateArray[0])
    href = "https://www.cic.hk" + item.get("href")
    url.append(href)
    fileName = href.split("/")[-1].split(".")[0]
    if not Path(year).exists():
        Path(year).mkdir()
    print(href)
    responseDetail = http.get(url=href, headers=headers)
    responseDetail.encoding = "utf-8"
    soupDetail = BeautifulSoup(responseDetail.text, "html.parser")
    divDetail = soupDetail.find("div", {"class": "cms-editor"})
    if divDetail is not None:
        print(divDetail)
        h1 = divDetail.find("h1")
        if h1 is not None:
            h1.decompose()
        print(divDetail)
        for img in divDetail.find_all("img"):
            src = "https://www.cic.hk" + img.get("src")
            print(src)
            name = src.split("/")[-1]
            name = name.replace(".jfif", ".jpg")
            print(name)
            img["src"] = "/content/dam/cic-data/cic/chairman-blog/media/" + year + "/" + name
            imgContent = requests.get(url=src, headers=headers).content
            if not Path(year + "/" + name).exists():
                with open(year + "/" + name, 'wb') as a:  # 将得到的二进制数据保存在图片中
                    a.write(imgContent)
        src = soupDetail.find("meta", {"property": "og:image"}).get("content")
        imgContent = requests.get(url=src, headers=headers).content
        name = src.split("/")[-1]
        name = name.replace(".jfif", ".jpg")
        if not Path(year + "/" + name).exists():
            with open(year + "/" + name, 'wb') as a:  # 将得到的二进制数据保存在图片中
                a.write(imgContent)
        thumbnail.append("/content/dam/cic-data/cic/chairman-blog/media/" + year + "/" + name)
        data.append(divDetail.prettify())
    else:
        src = soupDetail.find("meta", {"property": "og:image"}).get("content")
        imgContent = requests.get(url=src, headers=headers).content
        name = src.split("/")[-1]
        name = name.replace(".jfif", ".jpg")
        if not Path(year + "/" + name).exists():
            with open(year + "/" + name, 'wb') as a:  # 将得到的二进制数据保存在图片中
                a.write(imgContent)
        thumbnail.append("/content/dam/cic-data/cic/chairman-blog/media/" + year + "/" + name)
        data.append("Chinese version only")
data = {
    'ID': ids,
    'Date': date,
    'Title': title,
    'URL': url,
    'Content': data,
    'Thumbnail': thumbnail
}
df = pd.DataFrame(data)
# 导出到Excel文件
df.to_excel('output.xlsx', index=False)

# responseDetail = requests.get(url="https://www.cic.hk/chi/main/aboutcic/leadership/ChairmanBlog/blog-180.html",
#                               headers=headers)
# responseDetail.encoding = "utf-8"
# soupDetail = BeautifulSoup(responseDetail.text, "html.parser")
# divDetail = soupDetail.find("div", {"class": "about_blog_detail_inner"})
# # print(divDetail)
# for img in divDetail.find_all("img"):
#     src = "https://www.cic.hk" + img.get("src")
#     print(src)
#     name = src.split("/")[-1]
#     print(name)
#     img["src"] = "/content/dam/cic-data/cic/chairman-blog/media/"+name
# imgContent = requests.get(url=src, headers=headers).content
# with open(name , 'wb') as a:  # 将得到的二进制数据保存在图片中
#     a.write(imgContent)
