import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import os
from urllib.parse import urljoin
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("crawler.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class UniversitySafetyRegulationsCrawler:
    def __init__(self):
        # 请求头设置
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2',
        }
        
        # 江苏省主要高校列表及其官网
        self.universities = [
            {'name': '南京大学', 'url': 'https://www.nju.edu.cn/'},
            {'name': '东南大学', 'url': 'https://www.seu.edu.cn/'},
            {'name': '苏州大学', 'url': 'https://www.suda.edu.cn/'},
            {'name': '南京航空航天大学', 'url': 'https://www.nuaa.edu.cn/'},
            {'name': '南京理工大学', 'url': 'https://www.njust.edu.cn/'},
            {'name': '中国矿业大学', 'url': 'https://www.cumt.edu.cn/'},
            {'name': '河海大学', 'url': 'https://www.hhu.edu.cn/'},
            {'name': '江南大学', 'url': 'https://www.jiangnan.edu.cn/'},
            {'name': '南京农业大学', 'url': 'https://www.njau.edu.cn/'},
            {'name': '中国药科大学', 'url': 'https://www.cpu.edu.cn/'},
            {'name': '南京师范大学', 'url': 'https://www.nnu.edu.cn/'},
            {'name': '南京工业大学', 'url': 'https://www.njtech.edu.cn/'},
            {'name': '南京邮电大学', 'url': 'https://www.njupt.edu.cn/'},
            {'name': '南京林业大学', 'url': 'https://www.njfu.edu.cn/'},
            {'name': '南京信息工程大学', 'url': 'https://www.nuist.edu.cn/'},
            {'name': '南京医科大学', 'url': 'https://www.njmu.edu.cn/'},
            {'name': '南京中医药大学', 'url': 'https://www.njucm.edu.cn/'},
            {'name': '南京财经大学', 'url': 'https://www.nufe.edu.cn/'},
            {'name': '南京艺术学院', 'url': 'https://www.nua.edu.cn/'},
            {'name': '南京体育学院', 'url': 'https://www.nipes.cn/'},
            {'name': '江苏第二师范学院', 'url': 'https://www.jssnnu.edu.cn/'},
            {'name': '南京特殊教育师范学院', 'url': 'https://www.njts.edu.cn/'},
            {'name': '江苏警官学院', 'url': 'https://www.jspi.cn/'},
            {'name': '扬州大学', 'url': 'https://www.yzu.edu.cn/'},
            {'name': '江苏大学', 'url': 'https://www.ujs.edu.cn/'},
            {'name': '徐州医科大学', 'url': 'https://www.xzhmu.edu.cn/'},
            {'name': '江苏师范大学', 'url': 'https://www.jsnu.edu.cn/'},
            {'name': '淮阴师范学院', 'url': 'https://www.hytc.edu.cn/'},
            {'name': '淮阴工学院', 'url': 'https://www.hyit.edu.cn/'},
            {'name': '盐城师范学院', 'url': 'https://www.yctu.edu.cn/'},
            {'name': '盐城工学院', 'url': 'https://www.ycit.edu.cn/'},
            {'name': '苏州科技大学', 'url': 'https://www.usts.edu.cn/'},
            {'name': '常熟理工学院', 'url': 'https://www.cslg.edu.cn/'},
            {'name': '常州大学', 'url': 'https://www.cczu.edu.cn/'},
            {'name': '江苏理工学院', 'url': 'https://www.jstu.edu.cn/'},
            {'name': '泰州学院', 'url': 'https://www.tzc.edu.cn/'},
            {'name': '徐州工程学院', 'url': 'https://www.xzit.edu.cn/'},
            {'name': '南通大学', 'url': 'https://www.ntu.edu.cn/'},
            {'name': '南京工程学院', 'url': 'https://www.njit.edu.cn/'},
            {'name': '江苏科技大学', 'url': 'https://www.just.edu.cn/'},
            {'name': '南京审计大学', 'url': 'https://www.nau.edu.cn/'},
            {'name': '南京晓庄学院', 'url': 'https://www.njxzc.edu.cn/'},
            {'name': '江苏海洋大学', 'url': 'https://www.lytu.edu.cn/'},
            {'name': '南京传媒学院', 'url': 'https://www.cucn.edu.cn/'},
            {'name': '南京工业职业技术大学', 'url': 'https://www.njpi.edu.cn/'},
            {'name': '南京森林警察学院', 'url': 'https://www.forestpolice.net/'},
            {'name': '常州工学院', 'url': 'https://www.czu.cn/'},
            {'name': '南京师范大学中北学院', 'url': 'https://zbxy.nnu.edu.cn/'},
            {'name': '南京医科大学康达学院', 'url': 'https://kdc.njmu.edu.cn/'},
            {'name': '南京理工大学紫金学院', 'url': 'https://www.njustzj.edu.cn/'},
            {'name': '南京信息工程大学滨江学院', 'url': 'https://www.bjxy.edu.cn/'},
            {'name': '南京邮电大学通达学院', 'url': 'https://www.tdxy.edu.cn/'},
            {'name': '东南大学成贤学院', 'url': 'https://cxxy.seu.edu.cn/'},
            {'name': '苏州城市学院', 'url': 'https://www.sdc.edu.cn/'},
            {'name': '无锡学院', 'url': 'https://www.wxu.edu.cn/'},
            {'name': '南京理工大学泰州科技学院', 'url': 'https://www.nustti.edu.cn/'},
            {'name': '南京师范大学泰州学院', 'url': 'https://www.nnutc.edu.cn/'},
            {'name': '江苏大学京江学院', 'url': 'https://jjxy.ujs.edu.cn/'},
            {'name': '扬州大学广陵学院', 'url': 'https://glxy.yzu.edu.cn/'},
            {'name': '江苏师范大学科文学院', 'url': 'https://kwxy.jsnu.edu.cn/'},
            {'name': '南通大学杏林学院', 'url': 'https://xlxy.ntu.edu.cn/'},
            {'name': '常州大学怀德学院', 'url': 'https://hdxy.cczu.edu.cn/'},
            {'name': '苏州科技大学天平学院', 'url': 'https://tpxy.usts.edu.cn/'},
            {'name': '江苏科技大学苏州理工学院', 'url': 'https://slxy.just.edu.cn/'},
            {'name': '南京审计大学金审学院', 'url': 'https://jsjs.nau.edu.cn/'},
            {'name': '江苏经贸职业技术学院', 'url': 'https://www.jvic.edu.cn/'},
            {'name': '江苏建筑职业技术学院', 'url': 'https://www.jsjzi.edu.cn/'},
            {'name': '江苏农林职业技术学院', 'url': 'https://www.jsafc.edu.cn/'},
            {'name': '无锡职业技术学院', 'url': 'https://www.wxvtc.edu.cn/'},
            {'name': '徐州工业职业技术学院', 'url': 'https://www.xzgyxy.edu.cn/'},
            {'name': '江苏食品药品职业技术学院', 'url': 'https://www.jsfpc.edu.cn/'}    ]
        
        
        # 关键词，用于搜索实验室安全相关内容
        self.keywords = ['实验室安全', '实验室管理', '安全规程', '安全制度', '安全规范', '实验室规则', '实验安全']
        
        # 创建结果存储目录
        self.output_dir = 'regulations_data'
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        # 结果数据
        self.results = []
    
    def crawl(self):
        """主爬虫函数"""
        logger.info(f"开始爬取江苏省{len(self.universities)}所高校的实验室安全规章制度")
        
        for i, university in enumerate(self.universities, 1):
            try:
                logger.info(f"正在处理 {i}/{len(self.universities)}: {university['name']}")
                self.crawl_university(university)
                # 避免请求过快，设置延迟
                time.sleep(2)
            except Exception as e:
                logger.error(f"处理 {university['name']} 时出错: {str(e)}")
                continue
        
        # 保存结果
        self.save_results()
        logger.info("爬取完成")
    
    def crawl_university(self, university):
        """爬取单个高校的实验室安全规章制度"""
        name = university['name']
        url = university['url']
        
        try:
            # 获取首页内容
            response = requests.get(url, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 搜索实验室安全相关链接
            safety_links = self.find_safety_links(soup, url)
            
            # 如果没有找到相关链接，尝试从安全管理部门查找
            if not safety_links:
                safety_links = self.search_department_pages(soup, url)
            
            # 爬取找到的链接
            if safety_links:
                for link_info in safety_links:
                    regulation_url = link_info['url']
                    regulation_title = link_info.get('title', '未命名')
                    self.crawl_regulation(name, regulation_title, regulation_url)
            else:
                logger.warning(f"在 {name} 官网未找到明确的实验室安全规章制度链接")
                self.results.append({
                    'university': name,
                    'url': url,
                    'title': '未找到相关规章制度',
                    'content': '',
                    'regulation_url': '',
                    'crawl_time': time.strftime('%Y-%m-%d %H:%M:%S')
                })
        except Exception as e:
            logger.error(f"访问 {name} 官网时出错: {str(e)}")
    
    def find_safety_links(self, soup, base_url):
        """从页面中查找包含安全关键词的链接"""
        links = []
        
        # 查找所有链接
        for a_tag in soup.find_all('a', href=True):
            href = a_tag.get('href')
            text = a_tag.get_text().strip()
            
            # 跳过空链接或javascript链接
            if not href or href.startswith('javascript:'):
                continue
            
            # 完整URL
            full_url = urljoin(base_url, href)
            
            # 检查链接文本或href中是否包含关键词
            for keyword in self.keywords:
                if keyword in text or keyword in href:
                    links.append({'url': full_url, 'title': text})
                    break
        
        # 去重
        unique_links = []
        seen = set()
        for link in links:
            if link['url'] not in seen:
                seen.add(link['url'])
                unique_links.append(link)
        
        return unique_links
    
    def search_department_pages(self, soup, base_url):
        """尝试从安全管理部门页面查找"""
        dept_keywords = ['实验室管理', '资产管理', '设备处', '安全管理', '后勤处', '保卫处']
        links = []
        
        # 先找部门链接
        dept_links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag.get('href')
            text = a_tag.get_text().strip()
            
            if any(dept_keyword in text for dept_keyword in dept_keywords):
                full_url = urljoin(base_url, href)
                dept_links.append(full_url)
        
        # 限制部门链接数量，避免过多请求
        dept_links = dept_links[:5]
        
        # 访问每个部门页面查找安全规章制度
        for dept_url in dept_links:
            try:
                response = requests.get(dept_url, headers=self.headers, timeout=10)
                response.encoding = 'utf-8'
                dept_soup = BeautifulSoup(response.text, 'lxml')
                
                # 在部门页面中查找安全链接
                dept_safety_links = self.find_safety_links(dept_soup, dept_url)
                links.extend(dept_safety_links)
                
                # 避免请求过快
                time.sleep(1)
            except Exception as e:
                logger.debug(f"访问部门页面 {dept_url} 时出错: {str(e)}")
                continue
        
        # 去重
        unique_links = []
        seen = set()
        for link in links:
            if link['url'] not in seen:
                seen.add(link['url'])
                unique_links.append(link)
        
        return unique_links
    
    def crawl_regulation(self, university, title, url):
        """爬取具体的规章制度内容"""
        try:
            logger.info(f"正在爬取 {university} - {title}: {url}")
            
            response = requests.get(url, headers=self.headers, timeout=15)
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 尝试提取正文内容
            content = self.extract_content(soup)
            
            if content.strip():
                self.results.append({
                    'university': university,
                    'title': title,
                    'content': content,
                    'url': url,
                    'crawl_time': time.strftime('%Y-%m-%d %H:%M:%S')
                })
                
                # 保存单独的文本文件
                self.save_regulation_as_text(university, title, content)
            else:
                logger.warning(f"未能提取 {university} - {title} 的有效内容")
                self.results.append({
                    'university': university,
                    'title': title,
                    'content': '未能提取有效内容',
                    'url': url,
                    'crawl_time': time.strftime('%Y-%m-%d %H:%M:%S')
                })
                
        except Exception as e:
            logger.error(f"爬取 {university} - {title} 时出错: {str(e)}")
            self.results.append({
                'university': university,
                'title': title,
                'content': f'爬取错误: {str(e)}',
                'url': url,
                'crawl_time': time.strftime('%Y-%m-%d %H:%M:%S')
            })
    
    def extract_content(self, soup):
        """从页面中提取正文内容"""
        # 尝试常见的正文容器标签和class
        content_tags = ['div', 'article', 'section']
        content_classes = ['content', 'article-content', 'main-content', 'text', 'content-main']
        
        # 先尝试按class查找
        for tag in content_tags:
            for class_name in content_classes:
                content_element = soup.find(tag, class_=lambda x: x and class_name in x.lower())
                if content_element:
                    return self.clean_content(content_element.get_text())
        
        # 尝试直接查找包含大量文本的div
        max_text_length = 0
        best_element = None
        
        for div in soup.find_all('div'):
            text = div.get_text().strip()
            if len(text) > max_text_length and len(text) > 200:  # 至少200字符
                max_text_length = len(text)
                best_element = div
        
        if best_element:
            return self.clean_content(best_element.get_text())
        
        # 如果都不行，返回整个body的文本（会有较多杂质）
        body = soup.find('body')
        if body:
            return self.clean_content(body.get_text())
        
        return ''
    
    def clean_content(self, text):
        """清理文本内容，去除多余的空白字符"""
        # 去除多余的空白字符
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        return '\n'.join(lines)
    
    def save_regulation_as_text(self, university, title, content):
        """将规章制度保存为单独的文本文件"""
        # 文件名处理，去除非法字符
        safe_title = ''.join(c for c in title if c.isalnum() or c in (' ', '-', '_', '（', '）', '(', ')'))
        safe_university = ''.join(c for c in university if c.isalnum() or c in (' ', '-', '_'))
        
        # 创建学校文件夹
        university_dir = os.path.join(self.output_dir, safe_university)
        if not os.path.exists(university_dir):
            os.makedirs(university_dir)
        
        # 保存文件
        file_path = os.path.join(university_dir, f"{safe_title}.txt")
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"# {title}\n\n")
                f.write(content)
        except Exception as e:
            logger.error(f"保存文件 {file_path} 时出错: {str(e)}")
    
    def save_results(self):
        """保存所有爬取结果到Excel文件"""
        if not self.results:
            logger.warning("没有爬取到任何结果")
            return
        
        # 创建DataFrame
        df = pd.DataFrame(self.results)
        
        # 保存为Excel文件
        excel_path = os.path.join(self.output_dir, '江苏高校实验室安全规章制度汇总.xlsx')
        try:
            df.to_excel(excel_path, index=False, engine='openpyxl')
            logger.info(f"所有结果已保存到 {excel_path}")
        except Exception as e:
            logger.error(f"保存Excel文件时出错: {str(e)}")
            # 备用方案：保存为CSV
            csv_path = os.path.join(self.output_dir, '江苏高校实验室安全规章制度汇总.csv')
            try:
                df.to_csv(csv_path, index=False, encoding='utf-8-sig')
                logger.info(f"所有结果已保存到 {csv_path}")
            except Exception as e2:
                logger.error(f"保存CSV文件时也出错: {str(e2)}")

if __name__ == '__main__':
    crawler = UniversitySafetyRegulationsCrawler()
    crawler.crawl()