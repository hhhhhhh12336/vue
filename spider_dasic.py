import requests                  # 用于发送请求
from bs4 import BeautifulSoup    # 用于解析网页
import pandas as pd              # 用于保存数据到CSV
import time                      # 用于添加延时（好习惯）

# ==================== 1. 发送请求 ====================
url = "http://quotes.toscrape.com/"   # 要爬取的网页地址

# 模拟浏览器访问（非常重要！很多网站会检查这个）
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
}

# 发送 GET 请求
response = requests.get(url, headers=headers)

# 检查是否请求成功（200 表示成功）
if response.status_code == 200:
    print("✅ 请求成功！正在解析页面...")
else:
    print(f"❌ 请求失败，状态码: {response.status_code}")
    exit()  # 失败就停止

# ==================== 2. 解析 HTML ====================
# 使用 BeautifulSoup 解析网页内容
soup = BeautifulSoup(response.text, "html.parser")   # 推荐用 "lxml" 更快：BeautifulSoup(response.text, "lxml")

# ==================== 3. 提取数据 ====================
quotes_list = []   # 用来存放所有抓到的名言

# 找到页面上所有名言的容器（每个名言都在 <div class="quote"> 里面）
for quote in soup.find_all("div", class_="quote"):
    # 提取名言文本
    text = quote.find("span", class_="text").text.strip()
    # 提取作者
    author = quote.find("small", class_="author").text.strip()

    #提取标签
    tags_div = quote.find("div", class_="tags")
    if tags_div:
        tags  = tags_div.find_all("a", class_="tag")
        tags_list = [tag.text.strip() for tag in tags]
        tags_str = ", ".join(tags_list)  # 把标签列表转成字符串
    else:
        tags_str = ""  # 没有标签就留空

    
    # 把这条名言存成字典
    quotes_list.append({
        "名言": text,
        "作者": author,
        "标签": tags_str
    })


# ==================== 4. 保存数据 ====================
# 转成表格并保存为 CSV 文件（用 Excel 就能打开）
df = pd.DataFrame(quotes_list)
df.to_csv("quotes.csv", index=False, encoding="utf-8-sig")

print(f"🎉 爬取完成！共抓到 {len(quotes_list)} 条名言")
print("数据已保存到 quotes.csv 文件中")