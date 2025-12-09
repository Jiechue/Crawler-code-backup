import re
import urllib

import requests
from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path

domainUrl = 'https://www.cic.hk/chi/main/aboutcic/publications/annual_report_index/index.html'
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/108.0.0.0 Safari/537.36"
}
hrefs = []
ids = []
names = []
i = 0
response = requests.get(url=domainUrl, headers=headers)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")
for item in soup.find("table").find_all("tr"):
    if not i == 0:
        if item.find("a").get("href").startswith("http"):
            src = item.find("a").get("href")
        else:
            src = "https://www.cic.hk" + item.find("a").get("href")
        response = requests.get(url=src, headers=headers)
        contentType = response.headers.get('Content-Type', '').lower()
        pdfContent = response.content
        name = src.split("/")[-1]
        name = name.lower()
        name = name.replace(" ", "-").replace("%20", "-").replace("_", "-").replace("---", "-").replace("--",
                                                                                                        "-").replace(
            "%", "")
        text = item.find("td").text
        print(text)
        match = re.search(r'\d{4}', text)
        if match:
            year = match.group()
            print(f"Year: {year}")
        else:
            print("Year not found.")
        # strs = ["-c-final", "-cfinal", "-chi", "-c", "-chin", "-(chi)", "-chi-final", "-chinese"]
        # for str in strs:

        # if not Path(year + "/" + name).exists():
        #     with open(year + "/" + name, 'wb') as a:  # 将得到的二进制数据保存在图片中
        #         a.write(pdfContent)
        if contentType == "application/pdf":
            hrefs.append("/content/dam/cic-data/cic/publications/media/annual-report" + "/" + year + "/" + name)
            ids.append(item.find("td").text)
            names.append(item.find("td").text)
            print(name)
            with open(name, 'wb') as a:  # 将得到的二进制数据保存在图片中
                a.write(pdfContent)
        else:
            response.encoding = "utf-8"
            soupDetail = BeautifulSoup(response.text, "html.parser")
            no = 0
            for detailItem in soupDetail.find("table").find_all("tr"):
                print(no)
                if no == 0:
                    no = no + 1
                    continue
                no = no + 1
                names.append(detailItem.find("td").text)
                ids.append(item.find("td").text)
                if detailItem.find("a").get("href").startswith("http"):
                    pdfSrc = detailItem.find("a").get("href")
                else:
                    pdfSrc = "https://www.cic.hk" + detailItem.find("a").get("href")
                print(pdfSrc)
                response = requests.get(url=src, headers=headers)
                contentType = response.headers.get('Content-Type', '').lower()
                pdfContent = response.content
                pdfName = pdfSrc.split("/")[-1]
                pdfName = pdfName.replace(".%20", "_")
                pdfName = pdfName.replace("%20", "_")
                pdfName = urllib.parse.unquote(pdfName)
                hrefs.append("/content/dam/cic-data/cic/publications/media/annual-report" + "/" + year + "/" + pdfName)
                print(pdfName)
                print(year)
                if not Path(year).exists():
                    Path(year).mkdir()
                if not Path(year + "/" + pdfName).exists():
                    responseSecond = requests.get(url=pdfSrc, headers=headers)
                    with open(year + "/" + pdfName, 'wb') as a:  # 将得到的二进制数据保存在图片中
                        a.write(responseSecond.content)
    i = i + 1
print(len(ids))
print(len(hrefs))
data = {
    'id': ids,
    'title': names,
    'href': hrefs
}
df = pd.DataFrame(data)
df.to_excel('output.xlsx', index=False)
