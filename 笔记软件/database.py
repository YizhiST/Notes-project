"""
database.py - 数据库操作模块

这个文件负责：
1. 创建数据库和表
2. 保存、读取、更新、删除论文数据

我们用 SQLite 数据库，它是一个文件型数据库，Python 自带支持，不需要额外安装。
"""

import sqlite3  # Python 内置的 SQLite 数据库模块
from datetime import datetime  # 用于记录时间


# ============================================================
# 数据库初始化
# ============================================================

def init_database():
    """
    初始化数据库：创建表（如果不存在的话）

    什么是"表"？
    - 表就像 Excel 表格，有行和列
    - 每一行是一篇论文的数据
    - 每一列是论文的一个属性（如标题、作者等）
    """

    # 连接数据库（如果文件不存在会自动创建）
    conn = sqlite3.connect('papers.db')

    # 创建一个"游标"，用它来执行 SQL 命令
    cursor = conn.cursor()

    # 创建文件夹表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS folders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,  -- 文件夹ID
            name TEXT NOT NULL,                    -- 文件夹名称
            icon TEXT DEFAULT '📁',                -- 文件夹图标（emoji）
            color TEXT DEFAULT '#4a90d9',          -- 文件夹颜色（用于显示）
            created_at TEXT                        -- 创建时间
        )
    ''')

    # 数据库迁移：为已存在的 folders 表添加 icon 字段（兼容旧数据）
    try:
        cursor.execute('ALTER TABLE folders ADD COLUMN icon TEXT DEFAULT "📁"')
    except sqlite3.OperationalError:
        pass  # 字段已存在

    # 创建项目表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,  -- 项目ID
            name TEXT NOT NULL,                    -- 项目名称
            icon TEXT DEFAULT '📁',                -- 项目图标（emoji）
            start_date TEXT,                       -- 开始日期（可选）
            deadline TEXT,                         -- 截止日期（可选）
            description TEXT,                      -- 项目描述（问题、目标、论点草案）
            writing_content TEXT,                  -- 写作内容（markdown）- legacy
            writing_core_summary TEXT,             -- 核心观点总结
            writing_claims TEXT,                   -- Claims（JSON格式）
            writing_outline TEXT,                  -- 论文结构/Outline（JSON格式）
            created_at TEXT,                       -- 创建时间
            updated_at TEXT                        -- 最后更新时间
        )
    ''')

    # 数据库迁移：为已存在的 projects 表添加新字段（兼容旧数据）
    try:
        cursor.execute('ALTER TABLE projects ADD COLUMN icon TEXT DEFAULT "📁"')
    except sqlite3.OperationalError:
        pass  # 字段已存在
    try:
        cursor.execute('ALTER TABLE projects ADD COLUMN writing_core_summary TEXT')
    except sqlite3.OperationalError:
        pass
    try:
        cursor.execute('ALTER TABLE projects ADD COLUMN writing_claims TEXT')
    except sqlite3.OperationalError:
        pass
    try:
        cursor.execute('ALTER TABLE projects ADD COLUMN writing_outline TEXT')
    except sqlite3.OperationalError:
        pass

    # 创建论文-项目关联表（多对多）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS paper_projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,  -- 关联ID
            paper_id INTEGER NOT NULL,             -- 论文ID
            project_id INTEGER NOT NULL,           -- 项目ID
            relevance_note TEXT,                   -- 项目透镜：论文对项目的相关性说明
            created_at TEXT,                       -- 创建时间
            updated_at TEXT,                       -- 最后更新时间
            FOREIGN KEY (paper_id) REFERENCES papers(id) ON DELETE CASCADE,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
            UNIQUE(paper_id, project_id)           -- 防止重复关联
        )
    ''')

    # 创建论文表
    # SQL 语句解释：
    # - CREATE TABLE IF NOT EXISTS: 如果表不存在就创建
    # - papers: 表的名字
    # - 每个字段格式: 字段名 数据类型
    # - TEXT: 文本类型
    # - INTEGER: 整数类型
    # - PRIMARY KEY: 主键，每条记录的唯一标识
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS papers (
            -- 基本信息（自动获取）
            id INTEGER PRIMARY KEY AUTOINCREMENT,  -- 自动递增的ID
            folder_id INTEGER,                     -- 所属文件夹ID（可以为空）
            doi TEXT,                              -- DOI 标识符
            title TEXT,                            -- 论文标题
            authors TEXT,                          -- 作者（多个作者用逗号分隔）
            year INTEGER,                          -- 发表年份
            journal TEXT,                          -- 期刊名称
            abstract TEXT,                         -- 摘要
            keywords TEXT,                         -- 关键词
            url TEXT,                              -- 论文链接

            -- 基本标记
            reading_status TEXT DEFAULT '未读',     -- 阅读状态：未读/在读/已读
            importance INTEGER DEFAULT 0,          -- 重要性评级：0-5星
            is_favorite INTEGER DEFAULT 0,         -- 是否收藏：0=否，1=是
            tags TEXT,                             -- 标签（用逗号分隔）

            -- 内容笔记
            research_question TEXT,                -- 研究问题
            methodology TEXT,                      -- 研究方法
            core_excerpts TEXT,                    -- 核心摘录
            key_findings TEXT,                     -- 关键发现

            -- 论证重构（重要！）
            main_claim TEXT,                       -- 核心论点
            premises TEXT,                         -- 前提假设
            evidence TEXT,                         -- 支撑证据
            reasoning TEXT,                        -- 推理逻辑
            limitations TEXT,                      -- 局限漏洞
            alternative_explanations TEXT,         -- 替代解释

            -- 我的思考
            insights TEXT,                         -- 对我的启发
            questions TEXT,                        -- 疑问与批判
            related_papers TEXT,                   -- 关联论文

            -- 元数据
            created_at TEXT,                       -- 创建时间
            updated_at TEXT                        -- 最后更新时间
        )
    ''')

    # 保存更改并关闭连接
    conn.commit()
    conn.close()

    print("✓ 数据库初始化完成！")


# ============================================================
# 论文操作：增删改查
# ============================================================

def add_paper(paper_data):
    """
    添加一篇新论文到数据库

    参数 paper_data 是一个字典，包含论文信息，例如：
    {
        'doi': '10.1000/xxx',
        'title': '论文标题',
        'authors': '作者1, 作者2',
        ...
    }

    返回：新论文的 ID
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    # 记录当前时间
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # 插入数据
    # ? 是占位符，实际值从后面的元组中取，这样可以防止 SQL 注入攻击
    cursor.execute('''
        INSERT INTO papers (
            folder_id, doi, title, authors, year, journal, abstract, keywords, url,
            reading_status, importance, is_favorite, tags,
            research_question, methodology, core_excerpts, key_findings,
            main_claim, premises, evidence, reasoning, limitations, alternative_explanations,
            insights, questions, related_papers,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        paper_data.get('folder_id', None),
        paper_data.get('doi', ''),
        paper_data.get('title', ''),
        paper_data.get('authors', ''),
        paper_data.get('year', None),
        paper_data.get('journal', ''),
        paper_data.get('abstract', ''),
        paper_data.get('keywords', ''),
        paper_data.get('url', ''),
        paper_data.get('reading_status', '未读'),
        paper_data.get('importance', 0),
        paper_data.get('is_favorite', 0),
        paper_data.get('tags', ''),
        paper_data.get('research_question', ''),
        paper_data.get('methodology', ''),
        paper_data.get('core_excerpts', ''),
        paper_data.get('key_findings', ''),
        paper_data.get('main_claim', ''),
        paper_data.get('premises', ''),
        paper_data.get('evidence', ''),
        paper_data.get('reasoning', ''),
        paper_data.get('limitations', ''),
        paper_data.get('alternative_explanations', ''),
        paper_data.get('insights', ''),
        paper_data.get('questions', ''),
        paper_data.get('related_papers', ''),
        now,  # created_at
        now   # updated_at
    ))

    # 获取新插入记录的 ID
    paper_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return paper_id


def get_all_papers():
    """
    获取所有论文列表

    返回：论文列表，每个论文是一个字典
    """
    conn = sqlite3.connect('papers.db')

    # 让查询结果可以用列名访问（比如 row['title']）
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    # 按更新时间倒序排列（最新的在前面）
    cursor.execute('SELECT * FROM papers ORDER BY updated_at DESC')

    # 把结果转换成字典列表
    papers = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return papers


def get_paper_by_id(paper_id):
    """
    根据 ID 获取单篇论文的详细信息

    参数：paper_id - 论文的 ID
    返回：论文信息字典，如果找不到返回 None
    """
    conn = sqlite3.connect('papers.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM papers WHERE id = ?', (paper_id,))
    row = cursor.fetchone()

    conn.close()

    if row:
        return dict(row)
    return None


def update_paper(paper_id, paper_data):
    """
    更新论文信息

    参数：
    - paper_id: 要更新的论文 ID
    - paper_data: 包含要更新字段的字典

    返回：是否更新成功
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    # 记录更新时间
    paper_data['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # 构建 UPDATE 语句
    # 动态生成要更新的字段
    fields = ', '.join([f'{key} = ?' for key in paper_data.keys()])
    values = list(paper_data.values())
    values.append(paper_id)  # WHERE 条件的值

    cursor.execute(f'UPDATE papers SET {fields} WHERE id = ?', values)

    conn.commit()
    success = cursor.rowcount > 0  # 如果影响了行数 > 0，说明更新成功
    conn.close()

    return success


def delete_paper(paper_id):
    """
    删除一篇论文

    参数：paper_id - 要删除的论文 ID
    返回：是否删除成功
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    cursor.execute('DELETE FROM papers WHERE id = ?', (paper_id,))

    conn.commit()
    success = cursor.rowcount > 0
    conn.close()

    return success


def search_papers(keyword):
    """
    搜索论文（在标题、作者、摘要、笔记中搜索）

    参数：keyword - 搜索关键词
    返回：匹配的论文列表
    """
    conn = sqlite3.connect('papers.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # 使用 LIKE 进行模糊搜索
    # % 是通配符，表示任意字符
    search_term = f'%{keyword}%'

    cursor.execute('''
        SELECT * FROM papers
        WHERE title LIKE ?
           OR authors LIKE ?
           OR abstract LIKE ?
           OR keywords LIKE ?
           OR core_excerpts LIKE ?
           OR main_claim LIKE ?
           OR insights LIKE ?
        ORDER BY updated_at DESC
    ''', (search_term,) * 7)  # 7 个占位符都用同一个搜索词

    papers = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return papers


# ============================================================
# 文件夹操作
# ============================================================

def create_folder(name, color='#4a90d9'):
    """
    创建新文件夹

    参数：
    - name: 文件夹名称
    - color: 文件夹颜色（十六进制颜色码）

    返回：新文件夹的 ID
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    cursor.execute('''
        INSERT INTO folders (name, color, created_at)
        VALUES (?, ?, ?)
    ''', (name, color, now))

    folder_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return folder_id


def get_all_folders():
    """
    获取所有文件夹

    返回：文件夹列表
    """
    conn = sqlite3.connect('papers.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM folders ORDER BY name')
    folders = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return folders


def get_folder_by_id(folder_id):
    """
    根据 ID 获取文件夹

    返回：文件夹信息字典
    """
    conn = sqlite3.connect('papers.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM folders WHERE id = ?', (folder_id,))
    row = cursor.fetchone()

    conn.close()
    return dict(row) if row else None


def delete_folder(folder_id):
    """
    删除文件夹（文件夹内的论文会变成"未分类"）

    参数：folder_id - 要删除的文件夹 ID
    返回：是否删除成功
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    # 先把文件夹内的论文设为未分类（folder_id = NULL）
    cursor.execute('UPDATE papers SET folder_id = NULL WHERE folder_id = ?', (folder_id,))

    # 删除文件夹
    cursor.execute('DELETE FROM folders WHERE id = ?', (folder_id,))

    conn.commit()
    success = cursor.rowcount > 0
    conn.close()

    return success


def rename_folder(folder_id, new_name):
    """
    重命名文件夹

    参数：
    - folder_id: 文件夹 ID
    - new_name: 新名称

    返回：是否成功
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    cursor.execute('UPDATE folders SET name = ? WHERE id = ?', (new_name, folder_id))

    conn.commit()
    success = cursor.rowcount > 0
    conn.close()

    return success


def update_folder_icon(folder_id, icon):
    """
    更新文件夹图标

    参数：
    - folder_id: 文件夹 ID
    - icon: 新图标（emoji）

    返回：是否成功
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    cursor.execute('UPDATE folders SET icon = ? WHERE id = ?', (icon, folder_id))

    conn.commit()
    success = cursor.rowcount > 0
    conn.close()

    return success


def get_papers_by_folder(folder_id):
    """
    获取某个文件夹内的所有论文

    参数：folder_id - 文件夹 ID，如果为 None 则获取未分类的论文

    返回：论文列表
    """
    conn = sqlite3.connect('papers.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if folder_id is None:
        cursor.execute('SELECT * FROM papers WHERE folder_id IS NULL ORDER BY updated_at DESC')
    else:
        cursor.execute('SELECT * FROM papers WHERE folder_id = ? ORDER BY updated_at DESC', (folder_id,))

    papers = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return papers


def move_paper_to_folder(paper_id, folder_id):
    """
    将论文移动到指定文件夹

    参数：
    - paper_id: 论文 ID
    - folder_id: 目标文件夹 ID（None 表示移到未分类）

    返回：是否成功
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    cursor.execute('UPDATE papers SET folder_id = ? WHERE id = ?', (folder_id, paper_id))

    conn.commit()
    success = cursor.rowcount > 0
    conn.close()

    return success


# ============================================================
# 项目操作（Projects）
# ============================================================

def create_project(name, start_date=None, deadline=None, description='', writing_content='', icon='📁'):
    """
    创建新项目

    参数：
    - name: 项目名称（必填）
    - start_date: 开始日期（可选）
    - deadline: 截止日期（可选）
    - description: 项目描述
    - writing_content: 写作内容（legacy）
    - icon: 项目图标（emoji）

    返回：新项目的 ID
    """
    import json
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # 初始化 Claims 和 Outline 默认结构
    default_claims = json.dumps([])  # 空列表
    default_outline = json.dumps([
        {"id": "intro", "type": "intro", "title": "Introduction", "content": "", "deletable": False},
        {"id": "conclusion", "type": "conclusion", "title": "Conclusion", "content": "", "deletable": False}
    ])

    cursor.execute('''
        INSERT INTO projects (name, icon, start_date, deadline, description, writing_content,
                             writing_core_summary, writing_claims, writing_outline,
                             created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, icon, start_date, deadline, description, writing_content,
          '', default_claims, default_outline, now, now))

    project_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return project_id


def get_all_projects():
    """
    获取所有项目列表

    返回：项目列表
    """
    conn = sqlite3.connect('papers.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM projects ORDER BY updated_at DESC')
    projects = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return projects


def get_project_by_id(project_id):
    """
    根据 ID 获取单个项目的详细信息

    参数：project_id - 项目的 ID
    返回：项目信息字典，如果找不到返回 None
    """
    conn = sqlite3.connect('papers.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM projects WHERE id = ?', (project_id,))
    row = cursor.fetchone()

    conn.close()

    if row:
        return dict(row)
    return None


def update_project(project_id, project_data):
    """
    更新项目信息

    参数：
    - project_id: 要更新的项目 ID
    - project_data: 包含要更新字段的字典

    返回：是否更新成功
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    # 记录更新时间
    project_data['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # 构建 UPDATE 语句
    fields = ', '.join([f'{key} = ?' for key in project_data.keys()])
    values = list(project_data.values())
    values.append(project_id)

    cursor.execute(f'UPDATE projects SET {fields} WHERE id = ?', values)

    conn.commit()
    success = cursor.rowcount > 0
    conn.close()

    return success


def delete_project(project_id):
    """
    删除项目（关联关系会被自动删除）

    参数：project_id - 要删除的项目 ID
    返回：是否删除成功
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    cursor.execute('DELETE FROM projects WHERE id = ?', (project_id,))

    conn.commit()
    success = cursor.rowcount > 0
    conn.close()

    return success


# ============================================================
# 论文-项目关联操作
# ============================================================

def add_paper_to_project(paper_id, project_id, relevance_note=''):
    """
    将论文添加到项目（或更新 relevance_note）

    参数：
    - paper_id: 论文 ID
    - project_id: 项目 ID
    - relevance_note: 项目透镜（这篇论文对项目的相关性）

    返回：关联 ID
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # 使用 INSERT OR REPLACE 避免重复
    cursor.execute('''
        INSERT INTO paper_projects (paper_id, project_id, relevance_note, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(paper_id, project_id)
        DO UPDATE SET relevance_note=excluded.relevance_note, updated_at=excluded.updated_at
    ''', (paper_id, project_id, relevance_note, now, now))

    relation_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return relation_id


def remove_paper_from_project(paper_id, project_id):
    """
    从项目中移除论文

    参数：
    - paper_id: 论文 ID
    - project_id: 项目 ID

    返回：是否成功
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    cursor.execute('DELETE FROM paper_projects WHERE paper_id = ? AND project_id = ?',
                   (paper_id, project_id))

    conn.commit()
    success = cursor.rowcount > 0
    conn.close()

    return success


def update_relevance_note(paper_id, project_id, relevance_note):
    """
    更新论文在项目中的相关性说明

    参数：
    - paper_id: 论文 ID
    - project_id: 项目 ID
    - relevance_note: 新的相关性说明

    返回：是否成功
    """
    conn = sqlite3.connect('papers.db')
    cursor = conn.cursor()

    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    cursor.execute('''
        UPDATE paper_projects
        SET relevance_note = ?, updated_at = ?
        WHERE paper_id = ? AND project_id = ?
    ''', (relevance_note, now, paper_id, project_id))

    conn.commit()
    success = cursor.rowcount > 0
    conn.close()

    return success


def get_project_papers(project_id):
    """
    获取某个项目的所有论文（含 relevance_note）

    参数：project_id - 项目 ID

    返回：论文列表，每个论文包含 relevance_note 字段
    """
    conn = sqlite3.connect('papers.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('''
        SELECT p.*, pp.relevance_note, pp.id as relation_id
        FROM papers p
        INNER JOIN paper_projects pp ON p.id = pp.paper_id
        WHERE pp.project_id = ?
        ORDER BY pp.updated_at DESC
    ''', (project_id,))

    papers = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return papers


def get_paper_projects(paper_id):
    """
    获取某篇论文所属的所有项目（含 relevance_note）

    参数：paper_id - 论文 ID

    返回：项目列表，每个项目包含 relevance_note 字段
    """
    conn = sqlite3.connect('papers.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('''
        SELECT proj.*, pp.relevance_note, pp.id as relation_id
        FROM projects proj
        INNER JOIN paper_projects pp ON proj.id = pp.project_id
        WHERE pp.paper_id = ?
        ORDER BY proj.name
    ''', (paper_id,))

    projects = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return projects


# ============================================================
# 测试代码：直接运行这个文件时执行
# ============================================================

if __name__ == '__main__':
    # 初始化数据库
    init_database()
    print("数据库已创建！你可以查看 papers.db 文件。")
