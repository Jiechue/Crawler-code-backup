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

domainUrl = 'https://www.cic.hk/chi/main/aboutcic/news_and_updates/notices_and_announcements/notices_and_announcement/index.html'
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/108.0.0.0 Safari/537.36"
}

dates = []
ids = []
titles = []
hrefs = []
contents = []
i = 0
response = http.get(url=domainUrl, headers=headers)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")
for item in soup.find("table").find_all("tr"):
    if i == 0:
        i = i + 1
        continue
    tds = item.find_all("td")
    dateArray = tds[0].text.split(".")
    year = dateArray[2]
    month = dateArray[1]
    day = dateArray[0]
    ids.append("notice-" + year + month + day)
    titles.append(tds[1].text)
    dates.append(year + "/" + month + "/" + day)
    link = "https://www.cic.hk"+tds[1].find("a").get("href")
    print(link)
    response = http.get(url=link, headers=headers)
    contentType = response.headers.get('Content-Type', '').lower()
    if contentType == "application/pdf" or contentType in ["image/jpeg", "image/png", "image/gif"]:
        name = link.split("/")[-1]
        name = name.lower()
        name = name.replace(" ", "-").replace("%20", "-").replace("_", "-").replace("---", "-").replace("--",
                                                                                                        "-").replace(
            "%", "")
        pdfContent = response.content
        hrefs.append("/content/dam/cic-data/cic/council-meeting-notice-agenda/media/" + year + name)
        print(name)
        if not Path("pdf/" + year).exists():
            Path("pdf/" + year).mkdir()
        with open("pdf/" + year + "/" + name, 'wb') as a:  # 将得到的二进制数据保存在图片中
            a.write(pdfContent)
        contents.append("")
    else:
        response.encoding = "utf-8"
        soup = BeautifulSoup(response.text, "html.parser")
        contents.append(soup.find("div", {"class": "content_wrapper"}).prettify())
        hrefs.append("")
data = {
    'ID': ids,
    'Title': titles,
    'Content': contents,
    'Date': dates,
    'Redirect Link': hrefs
}
df = pd.DataFrame(data)
df.to_excel('output.xlsx', index=False)

