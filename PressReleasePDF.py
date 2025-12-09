import requests
from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path

domainUrl = 'https://www.cic.hk/eng/main/aboutcic/media_centre/press/press_release/'
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/108.0.0.0 Safari/537.36"
}
hrefs = []
ids = []
thumbnail = []
i = 0
response = requests.get(url=domainUrl, headers=headers)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")
for item in soup.find("table", {"class": "green stylish-table"}).find_all("tr"):
    if not i == 0:
        year = item.find("td").text.split(".")[-1]
        src = "https://www.cic.hk" + item.find("a").get("href")
        ids.append(item.find("td").text)
        if not Path(year).exists():
            Path(year).mkdir()
        pdfContent = requests.get(url=src, headers=headers).content
        name = src.split("/")[-1]
        name = name.lower()
        name = name.replace(" ", "-").replace("%20", "-").replace("_", "-").replace("---", "-").replace("--",
                                                                                                        "-").replace(
            "%", "")
        # strs = ["-c-final", "-cfinal", "-chi", "-c", "-chin", "-(chi)", "-chi-final", "-chinese"]
        # for str in strs:
        print(name)
        hrefs.append("/content/dam/cic-data/cic/press-release/media/" + year+ "/" + name)
        if not Path(year + "/" + name).exists():
            with open(year + "/" + name, 'wb') as a:  # 将得到的二进制数据保存在图片中
                a.write(pdfContent)
    i = i + 1
    data = {
        'Date': ids,
        'href': hrefs,
    }
    df = pd.DataFrame(data)
    # 导出到Excel文件
    df.to_excel('output.xlsx', index=False)
