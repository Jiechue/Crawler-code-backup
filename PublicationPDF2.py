import requests
from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path
import re

domainUrl = 'https://www.cic.hk/eng/main/aboutcic/publications/cic_post/index.html'
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/108.0.0.0 Safari/537.36"
}
hrefs = []
ids = []
i = 0
response = requests.get(url=domainUrl, headers=headers)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")
for item in soup.find("table").find_all("tr"):
    year = ""
    if not i == 0:
        # match = re.search(r'\b(\d{4})年', item.find("td").text)
        # if match:
        #     year = match.group(1)
        #     print(year)  # 输出：2017
        match = re.findall(r'\b\d{4}\b', item.find("td").text)
        if match:
            year = match[0]
            print(year)  # 输出：2017
        else:
            print("Year not found")
        if item.find("a"):
            if item.find("a").get("href").startswith("http"):
                src = item.find("a").get("href")
            else:
                src = "https://www.cic.hk" + item.find("a").get("href")
            response = requests.get(url=src, headers=headers)
            contentType = response.headers.get('Content-Type', '').lower()
            pdfContent = response.content
            if not Path(year).exists():
                Path(year).mkdir()
            name = src.split("/")[-1]
            name = name.lower()
            name = name.replace(" ", "-").replace("%20", "-").replace("_", "-").replace("---", "-").replace("--",
                                                                                                            "-").replace(
                "%", "")
            # strs = ["-c-final", "-cfinal", "-chi", "-c", "-chin", "-(chi)", "-chi-final", "-chinese"]
            # for str in strs:

            # if not Path(year + "/" + name).exists():
            #     with open(year + "/" + name, 'wb') as a:  # 将得到的二进制数据保存在图片中
            #         a.write(pdfContent)
            if contentType == "application/pdf":
                ids.append(item.find("td").text)
                print(name)
                if year == '':
                    hrefs.append("/content/dam/cic-data/cic/publications/alert-and-message/media/" + name)
                    with open("pdf/" + name, 'wb') as a:  # 将得到的二进制数据保存在图片中
                        a.write(pdfContent)
                else:
                    hrefs.append("/content/dam/cic-data/cic/publications/alert-and-message/media/" + year + "/" + name)
                    with open(year + "/" + name, 'wb') as a:  # 将得到的二进制数据保存在图片中
                        a.write(pdfContent)
        else:
            ids.append(item.find("td").text)
            hrefs.append("")

        # else:
        #     response.encoding = "utf-8"
        #     soupDetail = BeautifulSoup(response.text, "html.parser")
        #     for a in soupDetail.find("div", {"class": "p_normaltxt blogtxt"}).find_all("a"):
        #         pdfName = a.get("title").replace(" ", "-").replace("%20", "-").replace("_", "-").replace("---",
        #                                                                                                  "-").replace(
        #             "--",
        #             "-").replace(
        #             "%", "")
        #         year = src.strip("/").split("/")[-1]
        #         print(pdfName)
        #         print(a.get("href"))
        #         ids.append(item.find("td").text)
        #         hrefs.append(("/content/dam/cic-data/cic/publications/annual-report/media/" + year + "/" + pdfName))
        #         if not Path(year).exists():
        #             Path(year).mkdir()
        #         responseSecond = requests.get(url="https://www.cic.hk" + a.get("href"), headers=headers)
        #         with open(year + "/" + pdfName, 'wb') as a:  # 将得到的二进制数据保存在图片中
        #             a.write(responseSecond.content)
    i = i + 1
print(len(ids))
print(len(hrefs))
data = {
    'Date': ids,
    'href': hrefs
}
df = pd.DataFrame(data)
df.to_excel('output.xlsx', index=False)
