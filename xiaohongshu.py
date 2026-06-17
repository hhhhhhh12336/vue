import asyncio
from playwright.async_api import async_playwright
import os
import time
import random

async def main():
    # ==================== 配置区 ====================
    # 替换成你要练习的微博用户主页 URL（例如 https://weibo.com/u/你的uid）
    blogger_url = "https://weibo.com/u/你的uid"
    
    # 保存图片的文件夹（会自动创建）
    save_folder = "weibo_practice_images"
    os.makedirs(save_folder, exist_ok=True)
    
    async with async_playwright() as p:
        # 启动浏览器（有界面模式，方便你看到过程）
        browser = await p.chromium.launch(headless=False)  # headless=True 则无界面
        context = await browser.new_context(
            viewport={"width": 1200, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        
        page = await context.new_page()
        
        print("正在打开微博用户主页，请稍等...")
        await page.goto(blogger_url, wait_until="networkidle")
        await asyncio.sleep(5)   # 等待页面加载
        
        print("开始慢慢向下滚动加载微博（模拟真人）...")
        
        downloaded = 0
        max_images = 10   # ★★★ 严格限制最多下载 10 张图片，练习用请勿改大 ★★★
        
        while downloaded < max_images:
            # 滚动到底部加载更多微博
            await page.evaluate("window.scrollBy(0, 1500)")
            await asyncio.sleep(random.uniform(2, 4))   # 随机等待 2-4 秒
            
            # 提取当前页面可见的图片（微博里的图片，sinaimg域名）
            images = await page.locator('img').all()
            
            for img in images:
                if downloaded >= max_images:
                    break
                
                # 微博图片可能懒加载，src可能是占位符，尝试多个属性
                src = await img.get_attribute('src')
                if not src or 'sinaimg' not in src:
                    src = await img.get_attribute('data-src') or src
                if not src or 'sinaimg' not in src:
                    src = await img.get_attribute('data-original') or src
                
                if src and 'sinaimg' in src:
                    try:
                        # 补全协议相对URL
                        if src.startswith('//'):
                            src = 'https:' + src
                            
                        response = await page.request.get(src)
                        if response.ok:
                            img_name = f"image_{downloaded+1}_{int(time.time())}.jpg"
                            img_path = os.path.join(save_folder, img_name)
                            
                            with open(img_path, "wb") as f:
                                f.write(await response.body())
                            
                            print(f"✅ 已下载第 {downloaded+1} 张图片 → {img_name}")
                            downloaded += 1
                            await asyncio.sleep(random.uniform(1.5, 3))  # 下载间隔
                    except:
                        pass  # 下载失败就跳过
            
            # 如果滚动几次都没新内容，可适当增加滚动次数
            if downloaded >= max_images:
                break
        
        print(f"\n练习结束！共下载 {downloaded} 张图片，保存在文件夹：{save_folder}")
        await asyncio.sleep(3)
        await browser.close()

# 运行
asyncio.run(main())