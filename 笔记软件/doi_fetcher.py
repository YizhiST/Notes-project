"""
doi_fetcher.py - DOI 论文信息获取模块

这个文件负责：
1. 从 DOI 或链接中提取 DOI
2. 调用 CrossRef API 获取论文的元数据（标题、作者等）

什么是 DOI？
- DOI (Digital Object Identifier) 是数字对象标识符
- 每篇论文都有唯一的 DOI，就像论文的"身份证号"
- 例如：10.1038/nature12373

什么是 CrossRef API？
- CrossRef 是一个学术元数据服务
- 我们可以用 DOI 向它查询论文信息
- 完全免费，不需要注册
"""

import re       # 正则表达式，用于从文本中提取 DOI
import urllib.request  # Python 内置的网络请求模块
import urllib.error
import json     # 处理 JSON 数据
import ssl      # 用于处理 HTTPS 连接
from html.parser import HTMLParser  # 用于解析 HTML 获取关键词

# 创建一个不验证证书的 SSL 上下文（解决 Mac 上的证书问题）
# 注意：这在个人学习项目中可以使用，生产环境应该正确配置证书
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE


def fetch_keywords_from_webpage(doi, debug=False):
    """
    从论文网页抓取关键词

    尝试从以下位置获取关键词：
    1. meta标签（name="keywords" 或 property="article:tag"）
    2. JSON-LD 结构化数据
    3. HTML中的关键词部分

    参数：doi - 论文的 DOI
    返回：关键词列表，如果获取失败返回空列表
    """
    url = f'https://doi.org/{doi}'

    try:
        # 创建请求
        request = urllib.request.Request(
            url,
            headers={
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
        )

        # 获取网页内容
        with urllib.request.urlopen(request, timeout=15, context=ssl_context) as response:
            # 读取 HTML 内容
            html_content = response.read().decode('utf-8', errors='ignore')

        keywords = []

        # 方法1：从 meta 标签提取关键词（多种格式）
        # 包括：keywords, citation_keywords, dc.subject 等
        meta_patterns = [
            r'<meta\s+name=["\']keywords["\']\s+content=["\'](.*?)["\']',
            r'<meta\s+content=["\'](.*?)["\']\s+name=["\']keywords["\']',
            r'<meta\s+name=["\']citation_keywords["\']\s+content=["\'](.*?)["\']',
            r'<meta\s+name=["\']dc\.subject["\']\s+content=["\'](.*?)["\']',  # Dublin Core
            r'<meta\s+name=["\']prism\.keyword["\']\s+content=["\'](.*?)["\']',  # PRISM
        ]
        for pattern in meta_patterns:
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            for match in matches:
                # 对于某些格式（如dc.subject），每个meta标签只包含一个关键词
                keywords.extend([kw.strip() for kw in match.split(',') if kw.strip()])

        # 方法2：从 JSON-LD 提取关键词
        jsonld_matches = re.findall(
            r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
            html_content,
            re.DOTALL | re.IGNORECASE
        )
        for jsonld in jsonld_matches:
            try:
                data = json.loads(jsonld)
                # 提取 keywords 字段
                if isinstance(data, dict):
                    if 'keywords' in data:
                        kws = data['keywords']
                        if isinstance(kws, str):
                            keywords.extend([k.strip() for k in kws.split(',')])
                        elif isinstance(kws, list):
                            keywords.extend([str(k).strip() for k in kws])
            except:
                pass

        # 方法3：匹配 <meta property="article:tag" content="...">
        article_tags = re.findall(
            r'<meta\s+property=["\']article:tag["\']\s+content=["\'](.*?)["\']',
            html_content,
            re.IGNORECASE
        )
        keywords.extend([tag.strip() for tag in article_tags])

        # 去重并过滤
        seen = set()
        unique_keywords = []
        for kw in keywords:
            kw_cleaned = kw.strip()
            kw_lower = kw_cleaned.lower()
            # 过滤掉太短、太长或包含特殊字符的"关键词"
            if (kw_cleaned and
                len(kw_cleaned) > 2 and
                len(kw_cleaned) < 100 and
                kw_lower not in seen and
                not kw_cleaned.startswith('http')):  # 过滤掉URL
                seen.add(kw_lower)
                unique_keywords.append(kw_cleaned)

        return unique_keywords[:10]  # 最多返回10个关键词

    except Exception as e:
        if debug:
            print(f"从网页获取关键词时出错: {e}")
        return []


def extract_doi(text):
    """
    从文本中提取 DOI

    支持的格式：
    - 纯 DOI：10.1038/nature12373
    - doi.org 链接：https://doi.org/10.1038/nature12373
    - dx.doi.org 链接：http://dx.doi.org/10.1038/nature12373

    参数：text - 用户输入的文本
    返回：提取出的 DOI，如果找不到返回 None
    """
    # 先清理文本（去掉首尾空格）
    text = text.strip()

    # DOI 的正则表达式模式
    # 解释：
    # - 10\. : DOI 都以 "10." 开头
    # - \d{4,9} : 后面跟着 4-9 位数字（注册机构代码）
    # - / : 斜杠分隔符
    # - [^\s]+ : 后缀部分（任意非空格字符）
    doi_pattern = r'10\.\d{4,9}/[^\s]+'

    # 在文本中搜索 DOI
    match = re.search(doi_pattern, text)

    if match:
        # 找到了，返回 DOI
        doi = match.group()
        # 清理可能的尾随标点
        doi = doi.rstrip('.,;:')
        return doi

    return None


def fetch_paper_info(doi):
    """
    通过 DOI 从 CrossRef API 获取论文信息

    参数：doi - 论文的 DOI
    返回：论文信息字典，如果获取失败返回 None

    CrossRef API 地址：https://api.crossref.org/works/{DOI}
    """
    # 构建 API 请求地址
    url = f'https://api.crossref.org/works/{doi}'

    try:
        # 创建请求对象
        # 添加 User-Agent 头，这是网络礼仪，告诉服务器我们是谁
        request = urllib.request.Request(
            url,
            headers={
                'User-Agent': 'PaperNotes/1.0 (Academic Notes App; Personal Use)'
            }
        )

        # 发送请求并获取响应
        # 使用 ssl_context 来处理 HTTPS 连接
        with urllib.request.urlopen(request, timeout=10, context=ssl_context) as response:
            # 读取响应数据
            data = response.read().decode('utf-8')
            # 解析 JSON
            result = json.loads(data)

        # 提取我们需要的信息
        # CrossRef 返回的数据结构比较复杂，我们只取需要的部分
        message = result.get('message', {})

        # 提取作者
        # CrossRef 返回的作者是一个列表，每个作者有 given（名）和 family（姓）
        authors_list = message.get('author', [])
        authors = ', '.join([
            f"{a.get('given', '')} {a.get('family', '')}".strip()
            for a in authors_list
        ])

        # 提取年份
        # 日期信息可能在 published-print、published-online 或 created 中
        year = None
        for date_field in ['published-print', 'published-online', 'created']:
            if date_field in message:
                date_parts = message[date_field].get('date-parts', [[]])
                if date_parts and date_parts[0]:
                    year = date_parts[0][0]  # 第一个元素是年份
                    break

        # 提取期刊名
        # 可能在 container-title 或 short-container-title 中
        journal_list = message.get('container-title', [])
        journal = journal_list[0] if journal_list else ''

        # 提取标题
        title_list = message.get('title', [])
        title = title_list[0] if title_list else ''

        # 提取摘要（有些论文没有）
        abstract = message.get('abstract', '')
        # 清理 HTML 标签（摘要可能包含 <p>、<jats:p> 等标签）
        abstract = re.sub(r'<[^>]+>', '', abstract)

        # 提取关键词（优先从 CrossRef API，如果没有则从网页抓取）
        crossref_keywords = message.get('subject', [])
        if crossref_keywords:
            keywords = ', '.join(crossref_keywords)
        else:
            # CrossRef 没有关键词，尝试从论文网页抓取
            print("  CrossRef 没有关键词，正在从论文网页抓取...")
            webpage_keywords = fetch_keywords_from_webpage(doi)
            keywords = ', '.join(webpage_keywords) if webpage_keywords else ''
            if keywords:
                print(f"  ✓ 从网页获取到 {len(webpage_keywords)} 个关键词")

        # 构建论文链接
        url = f'https://doi.org/{doi}'

        # 返回整理好的论文信息
        return {
            'doi': doi,
            'title': title,
            'authors': authors,
            'year': year,
            'journal': journal,
            'abstract': abstract,
            'keywords': keywords,
            'url': url
        }

    except urllib.error.HTTPError as e:
        # HTTP 错误（如 404 找不到）
        print(f"HTTP 错误: {e.code} - 找不到该 DOI 的论文信息")
        return None

    except urllib.error.URLError as e:
        # 网络错误（如无法连接）
        print(f"网络错误: {e.reason}")
        return None

    except json.JSONDecodeError:
        # JSON 解析错误
        print("数据解析错误")
        return None

    except Exception as e:
        # 其他错误
        print(f"获取论文信息时出错: {e}")
        return None


def get_paper_from_input(user_input):
    """
    从用户输入获取论文信息（便捷函数）

    这是给用户用的主要函数：
    1. 从输入中提取 DOI
    2. 调用 API 获取论文信息

    参数：user_input - 用户输入的 DOI 或链接
    返回：论文信息字典，失败返回 None
    """
    # 第一步：提取 DOI
    doi = extract_doi(user_input)

    if not doi:
        print("无法识别 DOI，请检查输入格式")
        print("支持的格式：")
        print("  - 10.1038/nature12373")
        print("  - https://doi.org/10.1038/nature12373")
        return None

    print(f"正在获取论文信息... (DOI: {doi})")

    # 第二步：获取论文信息
    paper_info = fetch_paper_info(doi)

    if paper_info:
        print(f"✓ 成功获取：{paper_info['title']}")
    else:
        print("✗ 获取失败，请检查 DOI 是否正确")

    return paper_info


# ============================================================
# 测试代码：直接运行这个文件时执行
# ============================================================

if __name__ == '__main__':
    # 测试用例
    test_inputs = [
        "10.1038/nature12373",  # 纯 DOI
        "https://doi.org/10.1016/j.neuron.2011.09.006",  # doi.org 链接
    ]

    for test in test_inputs:
        print(f"\n测试输入: {test}")
        print("-" * 50)
        result = get_paper_from_input(test)
        if result:
            print(f"  标题: {result['title']}")
            print(f"  作者: {result['authors']}")
            print(f"  年份: {result['year']}")
            print(f"  期刊: {result['journal']}")
