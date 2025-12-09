import time
import base64
import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from bs4 import BeautifulSoup
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pathlib import Path
import re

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

domainUrl = 'https://www.cic.hk/include/events-data.json'
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/108.0.0.0 Safari/537.36"
}
eventStartTime = []
eventEndTime = []
desc = []
title = []
category = []
dataType = []
data = []
ids = []
thumbnail = []
redirectLink = []
originalLink = []
picNo = 1
response = http.get(url=domainUrl, headers=headers)
for i in response.json():
    print(i)
    event_date = i["event_start_date"]
    year = int(event_date.split("-")[0])  # 提取年份
    if year < 2025 or year > 2025:  # 如果年份小于 2021，则跳过
        continue
    eventStartTime.append(i["event_start_date"])
    eventEndTime.append(i["event_end_date"])
    des = i["event_desc_en"]
    desc.append(des)
    category.append(i["event_type_en"])
    dataType.append("events")
    title.append(i["event_name_en"].replace("\u000b", ""))

    ids.append("events-" + i["event_start_date"].replace("-", ""))
    year = i["event_start_date"].split("-")[0]
    month = i["event_start_date"].split("-")[1].zfill(2)
    href = i["event_href_en"]
    if not Path(year).exists():
        Path(year).mkdir()
    if not Path(year + "/" + month).exists():
        Path(year + "/" + month).mkdir()
    if "http" not in href and ".html" in href:
        href = "https://www.cic.hk" + i["event_href_en"]
        originalLink.append(href)
        fileName = href.split("/")[-1].split(".")[0]
        print(href)
        # responseDetail = http.get(url=href, headers=headers)
        # responseDetail.encoding = "utf-8"
        # soupDetail = BeautifulSoup(responseDetail.text, "html.parser")
        # divDetail = soupDetail.find("div", {"class": "cms-editor"})
        # 初始化 Selenium WebDriver
        chrome_driver_path = "D:/chromedriver-win64/chromedriver.exe"  # 替换为实际路径
        service = Service(chrome_driver_path)
        driver = webdriver.Chrome(service=service)

        # 使用 Selenium 打开链接
        driver.get(href)

        try:
            # Increase timeout to 20 seconds
            element = WebDriverWait(driver, 20).until(
                EC.visibility_of_element_located((By.CLASS_NAME, "cms-editor"))
            )
            html_content = element.get_attribute("outerHTML")
            # 使用 BeautifulSoup 解析 HTML
            divDetail = BeautifulSoup(html_content, "html.parser")
            print("Element found!")
        except TimeoutException:
            print("Timeout: The element could not be located within the specified time.")
            print(driver.page_source)  # Debugging: Print the current page source
        finally:
            driver.quit()
        if divDetail is None:
            print("Element no found!")
            continue

        if divDetail is not None:
            h1 = divDetail.find("h1")
            if h1 is not None:
                h1.decompose()
            print(divDetail)
            for link in divDetail.find_all("a", href=True):
                if link["href"].endswith(".pdf"):
                    pdf_url = link["href"]
                    if not pdf_url.startswith("http"):
                        pdf_url = "https://www.cic.hk" + pdf_url
                    print(pdf_url)
                    name = pdf_url.split("/")[-1]
                    name = name.replace("%20", "-").replace("%", "-")
                    link["href"] = "/content/dam/cic-data/common/events/media/" + year + "/" + month + "/" + name
                    file_path = year + "/" + month + "/" + name

                    # Check if the file path exceeds 260 characters
                    if len(file_path) > 200:
                        # Truncate the file name to reduce the path length
                        max_name_length = 200 - len(
                            year + "/" + month + "/") - 40  # Account for directory and separator
                        name = name[:max_name_length]
                        file_path = year + "/" + month + "/" + name + ".pdf"

                    if not Path(file_path).exists():
                        try:
                            pdf_content = http.get(url=pdf_url, headers=headers).content
                            with open(file_path, 'wb') as f:
                                f.write(pdf_content)
                        except requests.RequestException as e:
                            print(f"Failed to fetch PDF from {pdf_url}: {e}")
                            continue  # Skip to the next iteration
            for img in divDetail.find_all("img"):
                if "data:image" not in img.get("src"):
                    src = "https://www.cic.hk" + img.get("src")
                    print(src)
                    name = src.split("/")[-1]
                    print(name)
                    name = name.replace("%20", "-").replace("%", "-")
                    img["src"] = "/content/dam/cic-data/common/events/media/" + year + "/" + month + "/" + name
                    if not Path(year + "/" + month + "/" + name).exists():
                        imgContent = http.get(url=src, headers=headers).content
                        with open(year + "/" + month + "/" + name, 'wb') as a:  # Save the binary data to an image
                            a.write(imgContent)
                else:
                    # Remove the prefix
                    base64_data = img.get("src").split(",")[1]

                    # Decode the base64 string
                    image_data = base64.b64decode(base64_data)
                    img[
                        "src"] = "/content/dam/cic-data/common/events/media/" + year + "/" + month + "/" + "picture-" + str(
                        picNo)
                    if not Path(year + "/" + month + "/" + "picture-" + str(picNo)).exists():
                        with open(year + "/" + month + "/" + "picture-" + str(picNo),
                                  'wb') as a:  # Save the binary data to an image
                            a.write(image_data)
                    picNo = picNo + 1
            if "http" not in i["event_img"]:
                thumbnailUrl = "https://www.cic.hk" + i["event_img"]
            else:
                thumbnailUrl = i["event_img"]
            name = thumbnailUrl.split("/")[-1]
            name = name.replace(".jfif", ".jpg")
            name = name.replace("%20", "-").replace("%", "-")
            if not Path(year + "/" + month + "/" + name).exists():
                imgContent = http.get(url=thumbnailUrl, headers=headers).content
                with open(year + "/" + month + "/" + name, 'wb') as a:  # Save the binary data to an image
                    a.write(imgContent)
            thumbnail.append("/content/dam/cic-data/common/events/media/" + year + "/" + month + "/" + name)
            data.append(divDetail.prettify())
            redirectLink.append("")
        else:
            data.append("")
            if "http" not in i["event_img"]:
                thumbnailUrl = "https://www.cic.hk" + i["event_img"]
            else:
                thumbnailUrl = i["event_img"]
            name = thumbnailUrl.split("/")[-1]
            name = name.replace(".jfif", ".jpg")
            name = name.replace("%20", "-").replace("%", "-")
            if not Path(year + "/" + month + "/" + name).exists():
                imgContent = http.get(url=thumbnailUrl, headers=headers).content
                with open(year + "/" + month + "/" + name, 'wb') as a:  # Save the binary data to an image
                    a.write(imgContent)
            thumbnail.append("/content/dam/cic-data/common/events/media/" + year + "/" + month + "/" + name)
            redirectLink.append(href)
    else:
        originalLink.append("")
        data.append("")
        if "http" not in i["event_img"]:
            thumbnailUrl = "https://www.cic.hk" + i["event_img"]
        else:
            thumbnailUrl = i["event_img"]
        name = thumbnailUrl.split("/")[-1]
        name = name.replace(".jfif", ".jpg")
        name = name.replace("%20", "-").replace("%", "-")
        if not Path(year + "/" + month + "/" + name).exists():
            imgContent = http.get(url=thumbnailUrl, headers=headers).content
            with open(year + "/" + month + "/" + name, 'wb') as a:  # Save the binary data to an image
                a.write(imgContent)
        thumbnail.append("/content/dam/cic-data/common/events/media/" + year + "/" + month + "/" + name)
        redirectLink.append(href)
    time.sleep(0.1)

len(ids)
len(data)
len(thumbnail)
len(redirectLink)
unique_ids = {}

for index, id_value in enumerate(ids):
    if id_value in unique_ids:
        count = unique_ids[id_value] + 1
        unique_ids[id_value] = count
        ids[index] = f"{id_value}-{count}"
    else:
        unique_ids[id_value] = 0


def remove_illegal_characters(text):
    # Remove non-printable characters using regex
    return re.sub(r'[\x00-\x1F\x7F]', '', text)


data = {
    'ID': ids,
    'Event Start Date': eventStartTime,
    'Event End Date': eventEndTime,
    'Title': title,
    'Meta Description': desc,
    'Category': category,
    'Content': data,
    'Thumbnail': thumbnail,
    'Data Type': dataType,
    'Redirect Link': redirectLink,
    'Original Link': originalLink
}
for key in data:
    data[key] = [remove_illegal_characters(str(value)) for value in data[key]]
df = pd.DataFrame(data)
# Export to Excel file
df.to_excel('output.xlsx', index=False)
