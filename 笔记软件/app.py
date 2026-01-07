"""
app.py - Flask 网站主程序

这个文件是网站的入口点，负责：
1. 启动网站服务器
2. 定义所有网页路径（URL）
3. 处理用户的请求（添加论文、查看笔记等）

什么是 Flask？
- Flask 是一个 Python 的"网页框架"
- 它帮我们处理繁琐的网络细节，让我们专注于业务逻辑
- 是最简单易学的 Python 网页框架之一
"""

from flask import Flask, render_template, request, redirect, url_for, jsonify

# 导入我们自己写的模块
from database import (
    init_database, add_paper, get_all_papers, get_paper_by_id,
    update_paper, delete_paper, search_papers,
    create_folder, get_all_folders, get_folder_by_id, delete_folder,
    rename_folder, update_folder_icon, get_papers_by_folder, move_paper_to_folder,
    # 项目相关函数
    create_project, get_all_projects, get_project_by_id, update_project, delete_project,
    add_paper_to_project, remove_paper_from_project, update_relevance_note,
    get_project_papers, get_paper_projects
)
from doi_fetcher import get_paper_from_input

# ============================================================
# 创建 Flask 应用
# ============================================================

# 创建一个 Flask 应用实例
# __name__ 告诉 Flask 当前文件的位置，用于找到模板和静态文件
app = Flask(__name__)

# ============================================================
# Jinja 自定义过滤器
# ============================================================

@app.template_filter('first_author')
def first_author_filter(authors):
    """提取第一作者姓名"""
    if not authors:
        return 'Unknown'
    return authors.split(',')[0].strip()

@app.template_filter('truncate')
def truncate_filter(text, length=50):
    """截断文本"""
    if not text:
        return ''
    if len(text) <= length:
        return text
    return text[:length] + '...'


# ============================================================
# 定义路由（网页路径）
# ============================================================

# 什么是"路由"？
# 路由就是 URL 和处理函数的对应关系
# 比如 @app.route('/') 表示访问网站首页时执行下面的函数

@app.route('/')
def index():
    """
    首页 - 显示所有论文列表

    当用户访问 http://localhost:5001/ 时执行这个函数
    """
    # 获取搜索关键词和文件夹筛选
    keyword = request.args.get('search', '')
    folder_id = request.args.get('folder')  # 文件夹筛选

    # 获取所有文件夹和项目（用于侧边栏显示）
    folders = get_all_folders()
    projects = get_all_projects()

    if keyword:
        # 如果有搜索关键词，显示搜索结果
        papers = search_papers(keyword)
        current_folder = None
    elif folder_id is not None:
        # 如果选择了文件夹，显示该文件夹内的论文
        if folder_id == 'none':
            # 显示未分类的论文
            papers = get_papers_by_folder(None)
            current_folder = {'id': 'none', 'name': '未分类'}
        else:
            papers = get_papers_by_folder(int(folder_id))
            current_folder = get_folder_by_id(int(folder_id))
    else:
        # 显示所有论文
        papers = get_all_papers()
        current_folder = None

    return render_template('index.html',
                         papers=papers,
                         folders=folders,
                         projects=projects,
                         current_folder=current_folder,
                         search_keyword=keyword)


@app.route('/add', methods=['GET', 'POST'])
def add_paper_page():
    """
    添加论文页面

    GET 请求：显示添加论文的表单
    POST 请求：处理表单提交，保存论文
    """
    if request.method == 'POST':
        # 用户提交了表单
        # 获取用户输入的 DOI
        doi_input = request.form.get('doi', '')

        if doi_input:
            # 尝试获取论文信息
            paper_info = get_paper_from_input(doi_input)

            if paper_info:
                # 成功获取，保存到数据库
                paper_id = add_paper(paper_info)
                # 跳转到论文详情页
                return redirect(url_for('paper_detail', paper_id=paper_id))
            else:
                # 获取失败，显示错误
                return render_template('add.html', error='无法获取论文信息，请检查 DOI 是否正确')

    # GET 请求，显示空表单
    return render_template('add.html')


@app.route('/paper/<int:paper_id>')
def paper_detail(paper_id):
    """
    论文详情页 - 显示论文信息和笔记

    <int:paper_id> 表示从 URL 中提取一个整数作为 paper_id
    例如：/paper/1 -> paper_id = 1
    """
    paper = get_paper_by_id(paper_id)

    if paper:
        # 获取该论文所属的所有项目（含 relevance_note）
        paper_projects_list = get_paper_projects(paper_id)
        # 获取所有项目（用于多选）
        all_projects = get_all_projects()
        return render_template('paper.html', paper=paper, paper_projects=paper_projects_list, all_projects=all_projects)
    else:
        return '论文不存在', 404


@app.route('/paper/<int:paper_id>/update', methods=['POST'])
def update_paper_notes(paper_id):
    """
    更新论文笔记

    这个路由只接受 POST 请求（表单提交）
    """
    # 从表单获取所有字段
    paper_data = {
        'reading_status': request.form.get('reading_status', '未读'),
        'importance': int(request.form.get('importance', 0)),
        'tags': request.form.get('tags', ''),

        # 内容笔记
        'research_question': request.form.get('research_question', ''),
        'methodology': request.form.get('methodology', ''),
        'core_excerpts': request.form.get('core_excerpts', ''),
        'key_findings': request.form.get('key_findings', ''),

        # 论证重构
        'main_claim': request.form.get('main_claim', ''),
        'premises': request.form.get('premises', ''),
        'evidence': request.form.get('evidence', ''),
        'reasoning': request.form.get('reasoning', ''),
        'limitations': request.form.get('limitations', ''),
        'alternative_explanations': request.form.get('alternative_explanations', ''),

        # 我的思考
        'insights': request.form.get('insights', ''),
        'questions': request.form.get('questions', ''),
        'related_papers': request.form.get('related_papers', ''),
    }

    # 更新数据库
    update_paper(paper_id, paper_data)

    # 如果表单包含项目更新标记，则更新项目关联
    if request.form.get('update_projects'):
        # 获取选中的项目ID列表
        selected_project_ids = request.form.getlist('project_ids')
        selected_project_ids = [int(pid) for pid in selected_project_ids if pid]

        # 获取当前论文所属项目
        current_projects = get_paper_projects(paper_id)
        current_project_ids = [p['id'] for p in current_projects]

        # 找出需要添加和删除的项目
        to_add = set(selected_project_ids) - set(current_project_ids)
        to_remove = set(current_project_ids) - set(selected_project_ids)

        # 执行添加
        for project_id in to_add:
            add_paper_to_project(paper_id, project_id)

        # 执行删除
        for project_id in to_remove:
            remove_paper_from_project(paper_id, project_id)

        # 更新 relevance_note（对于选中的项目）
        for project_id in selected_project_ids:
            relevance_note = request.form.get(f'relevance_note_{project_id}', '')
            update_relevance_note(paper_id, project_id, relevance_note)

    # 重定向回论文详情页
    return redirect(url_for('paper_detail', paper_id=paper_id))


@app.route('/paper/<int:paper_id>/delete', methods=['POST'])
def delete_paper_route(paper_id):
    """
    删除论文
    """
    delete_paper(paper_id)
    return redirect(url_for('index'))


# ============================================================
# 文件夹路由
# ============================================================

@app.route('/folder/create', methods=['POST'])
def create_folder_route():
    """创建新文件夹"""
    name = request.form.get('folder_name', '').strip()
    if name:
        create_folder(name)
    return redirect(url_for('index'))


@app.route('/folder/<int:folder_id>/delete', methods=['POST'])
def delete_folder_route(folder_id):
    """删除文件夹"""
    delete_folder(folder_id)
    return redirect(url_for('index'))


@app.route('/folder/<int:folder_id>/rename', methods=['POST'])
def rename_folder_route(folder_id):
    """重命名文件夹"""
    new_name = request.form.get('new_name', '').strip()
    if new_name:
        rename_folder(folder_id, new_name)
    return redirect(url_for('index'))


@app.route('/paper/<int:paper_id>/move', methods=['POST'])
def move_paper_route(paper_id):
    """移动论文到指定文件夹"""
    folder_id = request.form.get('folder_id')
    if folder_id == '' or folder_id == 'none':
        move_paper_to_folder(paper_id, None)
    else:
        move_paper_to_folder(paper_id, int(folder_id))
    # 返回到之前的页面
    return redirect(request.referrer or url_for('index'))


@app.route('/api/fetch-doi', methods=['POST'])
def api_fetch_doi():
    """
    API 接口：通过 DOI 获取论文信息

    这是一个 API 接口，返回 JSON 数据
    用于前端 JavaScript 调用
    """
    data = request.get_json()  # 获取 JSON 请求体
    doi_input = data.get('doi', '')

    paper_info = get_paper_from_input(doi_input)

    if paper_info:
        return jsonify({'success': True, 'paper': paper_info})
    else:
        return jsonify({'success': False, 'error': '无法获取论文信息'})


# ============================================================
# 自动保存 API 接口
# ============================================================

@app.route('/api/paper/<int:paper_id>/autosave', methods=['POST'])
def api_paper_autosave(paper_id):
    """
    API 接口：论文自动保存

    接收 JSON 数据，更新论文笔记字段
    返回：{ success: true/false, message: '...' }
    """
    data = request.get_json()

    if not data:
        return jsonify({'success': False, 'message': '无效的数据'})

    # 构建更新数据（只更新传入的字段）
    paper_data = {}
    allowed_fields = [
        'reading_status', 'importance', 'tags',
        'research_question', 'methodology', 'core_excerpts', 'key_findings',
        'main_claim', 'premises', 'evidence', 'reasoning', 'limitations', 'alternative_explanations',
        'insights', 'questions', 'related_papers'
    ]

    for field in allowed_fields:
        if field in data:
            paper_data[field] = data[field]

    if paper_data:
        success = update_paper(paper_id, paper_data)
        if success:
            return jsonify({'success': True, 'message': '已保存'})
        else:
            return jsonify({'success': False, 'message': '保存失败'})

    return jsonify({'success': True, 'message': '无更改'})


@app.route('/api/project/<int:project_id>/autosave', methods=['POST'])
def api_project_autosave(project_id):
    """
    API 接口：项目自动保存

    接收 JSON 数据，更新项目字段（包括写作区三板块）
    返回：{ success: true/false, message: '...' }
    """
    data = request.get_json()

    if not data:
        return jsonify({'success': False, 'message': '无效的数据'})

    # 构建更新数据（只更新传入的字段）
    project_data = {}
    allowed_fields = [
        'name', 'start_date', 'deadline', 'description', 'icon',
        'writing_content', 'writing_core_summary', 'writing_claims', 'writing_outline'
    ]

    for field in allowed_fields:
        if field in data:
            # 对于 JSON 字段，如果传入的是对象/数组，转换为 JSON 字符串
            value = data[field]
            if field in ['writing_claims', 'writing_outline'] and isinstance(value, (list, dict)):
                import json
                value = json.dumps(value, ensure_ascii=False)
            project_data[field] = value

    if project_data:
        success = update_project(project_id, project_data)
        if success:
            return jsonify({'success': True, 'message': '已保存'})
        else:
            return jsonify({'success': False, 'message': '保存失败'})

    return jsonify({'success': True, 'message': '无更改'})


@app.route('/api/folder/<int:folder_id>/icon', methods=['POST'])
def api_update_folder_icon(folder_id):
    """
    API 接口：更新文件夹图标

    请求体：{ icon: '📁' }
    返回：{ success: true/false }
    """
    data = request.get_json()
    icon = data.get('icon', '📁')

    success = update_folder_icon(folder_id, icon)
    return jsonify({'success': success})


@app.route('/api/project/<int:project_id>/icon', methods=['POST'])
def api_update_project_icon(project_id):
    """
    API 接口：更新项目图标

    请求体：{ icon: '📁' }
    返回：{ success: true/false }
    """
    data = request.get_json()
    icon = data.get('icon', '📁')

    success = update_project(project_id, {'icon': icon})
    return jsonify({'success': success})


@app.route('/api/paper/<int:paper_id>/projects', methods=['POST'])
def api_update_paper_projects(paper_id):
    """
    API 接口：更新论文所属项目（多行编辑器用）

    请求体：{
        projects: [
            { project_id: 1, relevance_note: '...' },
            { project_id: 2, relevance_note: '...' }
        ]
    }
    返回：{ success: true/false }
    """
    data = request.get_json()
    projects_data = data.get('projects', [])

    # 获取当前论文所属项目
    current_projects = get_paper_projects(paper_id)
    current_project_ids = set(p['id'] for p in current_projects)

    # 新的项目ID集合
    new_project_ids = set(p['project_id'] for p in projects_data if p.get('project_id'))

    # 需要删除的项目
    to_remove = current_project_ids - new_project_ids
    for project_id in to_remove:
        remove_paper_from_project(paper_id, project_id)

    # 需要添加或更新的项目
    for p in projects_data:
        project_id = p.get('project_id')
        relevance_note = p.get('relevance_note', '')
        if project_id:
            if project_id in current_project_ids:
                # 更新 relevance_note
                update_relevance_note(paper_id, project_id, relevance_note)
            else:
                # 添加新关联
                add_paper_to_project(paper_id, project_id, relevance_note)

    return jsonify({'success': True})


# ============================================================
# 项目路由
# ============================================================

@app.route('/projects')
def projects_list():
    """项目列表页"""
    projects = get_all_projects()
    return render_template('projects.html', projects=projects)


@app.route('/projects/create', methods=['POST'])
def create_project_route():
    """创建新项目"""
    name = request.form.get('name', '').strip()
    start_date = request.form.get('start_date', '').strip() or None
    deadline = request.form.get('deadline', '').strip() or None
    description = request.form.get('description', '').strip()

    if name:
        project_id = create_project(name, start_date, deadline, description)
        return redirect(url_for('project_detail', project_id=project_id))

    return redirect(url_for('projects_list'))


@app.route('/projects/<int:project_id>')
def project_detail(project_id):
    """项目详情页（含写作区和项目论文列表）"""
    project = get_project_by_id(project_id)

    if not project:
        return '项目不存在', 404

    # 获取项目内的论文
    project_papers = get_project_papers(project_id)

    # 获取所有论文（用于添加到项目）
    all_papers = get_all_papers()

    return render_template('project_detail.html',
                         project=project,
                         project_papers=project_papers,
                         all_papers=all_papers)


@app.route('/projects/<int:project_id>/update', methods=['POST'])
def update_project_route(project_id):
    """更新项目信息"""
    project_data = {
        'name': request.form.get('name', ''),
        'start_date': request.form.get('start_date', '') or None,
        'deadline': request.form.get('deadline', '') or None,
        'description': request.form.get('description', ''),
        'writing_content': request.form.get('writing_content', '')
    }

    update_project(project_id, project_data)
    return redirect(url_for('project_detail', project_id=project_id))


@app.route('/projects/<int:project_id>/delete', methods=['POST'])
def delete_project_route(project_id):
    """删除项目"""
    delete_project(project_id)
    return redirect(url_for('projects_list'))


@app.route('/projects/<int:project_id>/papers/add', methods=['POST'])
def add_paper_to_project_route(project_id):
    """添加论文到项目"""
    paper_id = request.form.get('paper_id')
    relevance_note = request.form.get('relevance_note', '')

    if paper_id:
        add_paper_to_project(int(paper_id), project_id, relevance_note)

    return redirect(url_for('project_detail', project_id=project_id))


@app.route('/projects/<int:project_id>/papers/<int:paper_id>/remove', methods=['POST'])
def remove_paper_from_project_route(project_id, paper_id):
    """从项目移除论文"""
    remove_paper_from_project(paper_id, project_id)
    return redirect(url_for('project_detail', project_id=project_id))


@app.route('/projects/<int:project_id>/papers/<int:paper_id>/relevance', methods=['POST'])
def update_relevance_note_route(project_id, paper_id):
    """更新论文的 relevance_note"""
    relevance_note = request.form.get('relevance_note', '')
    update_relevance_note(paper_id, project_id, relevance_note)

    # 根据来源返回
    if request.referrer and '/paper/' in request.referrer:
        return redirect(url_for('paper_detail', paper_id=paper_id))
    else:
        return redirect(url_for('project_detail', project_id=project_id))


@app.route('/paper/<int:paper_id>/projects/update', methods=['POST'])
def update_paper_projects_route(paper_id):
    """更新论文的所属项目（从论文详情页调用）"""
    # 获取选中的项目ID列表
    selected_project_ids = request.form.getlist('project_ids')
    selected_project_ids = [int(pid) for pid in selected_project_ids if pid]

    # 获取当前论文所属项目
    current_projects = get_paper_projects(paper_id)
    current_project_ids = [p['id'] for p in current_projects]

    # 找出需要添加和删除的项目
    to_add = set(selected_project_ids) - set(current_project_ids)
    to_remove = set(current_project_ids) - set(selected_project_ids)

    # 执行添加
    for project_id in to_add:
        add_paper_to_project(paper_id, project_id)

    # 执行删除
    for project_id in to_remove:
        remove_paper_from_project(paper_id, project_id)

    # 更新 relevance_note（对于选中的项目）
    for project_id in selected_project_ids:
        relevance_note = request.form.get(f'relevance_note_{project_id}', '')
        if relevance_note:
            update_relevance_note(paper_id, project_id, relevance_note)

    return redirect(url_for('paper_detail', paper_id=paper_id))


@app.route('/api/search-papers', methods=['GET'])
def api_search_papers():
    """
    API 接口：搜索论文（用于写作区引用插入）

    参数：
    - q: 搜索关键词（title/author/year/tag/DOI）
    - project_id: 可选，限制在项目内搜索

    返回：JSON 论文列表
    """
    query = request.args.get('q', '').strip()
    project_id = request.args.get('project_id', '').strip()

    if not query:
        return jsonify({'papers': []})

    # 如果指定了项目，只搜索项目内论文
    if project_id:
        papers = get_project_papers(int(project_id))
    else:
        papers = search_papers(query)

    # 过滤结果（如果已经是项目内搜索就不需要再过滤）
    if not project_id:
        # 全局搜索时过滤关键词
        filtered_papers = []
        query_lower = query.lower()
        for paper in papers:
            if (query_lower in (paper.get('title') or '').lower() or
                query_lower in (paper.get('authors') or '').lower() or
                query_lower in str(paper.get('year') or '') or
                query_lower in (paper.get('tags') or '').lower() or
                query_lower in (paper.get('doi') or '').lower()):
                filtered_papers.append(paper)
        papers = filtered_papers
    else:
        # 项目内搜索时过滤
        filtered_papers = []
        query_lower = query.lower()
        for paper in papers:
            if (query_lower in (paper.get('title') or '').lower() or
                query_lower in (paper.get('authors') or '').lower() or
                query_lower in str(paper.get('year') or '') or
                query_lower in (paper.get('tags') or '').lower() or
                query_lower in (paper.get('doi') or '').lower()):
                filtered_papers.append(paper)
        papers = filtered_papers

    # 限制返回数量
    papers = papers[:20]

    # 简化返回字段
    results = []
    for paper in papers:
        # 生成短标题（截取前50个字符）
        title = paper.get('title', '')
        short_title = title[:50] + '...' if len(title) > 50 else title

        # 提取第一作者
        authors = paper.get('authors', '')
        first_author = authors.split(',')[0].strip() if authors else 'Unknown'

        results.append({
            'id': paper['id'],
            'title': paper.get('title', ''),
            'short_title': short_title,
            'authors': paper.get('authors', ''),
            'first_author': first_author,
            'year': paper.get('year', ''),
            'doi': paper.get('doi', ''),
            'tags': paper.get('tags', ''),
            # 如果是项目内搜索，包含 relevance_note
            'relevance_note': paper.get('relevance_note', '') if project_id else '',
            # 内容笔记
            'research_question': paper.get('research_question', ''),
            'methodology': paper.get('methodology', ''),
            'core_excerpts': paper.get('core_excerpts', ''),
            'key_findings': paper.get('key_findings', '')
        })

    return jsonify({'papers': results})


# ============================================================
# 启动服务器
# ============================================================

if __name__ == '__main__':
    # 初始化数据库（如果表不存在会自动创建）
    init_database()

    # 启动 Flask 开发服务器
    # debug=True: 开启调试模式，代码修改后自动重启
    # host='127.0.0.1': 只允许本机访问
    # port=5000: 端口号，访问地址是 http://localhost:5000
    print("\n" + "=" * 50)
    print("论文笔记软件启动成功！")
    print("请在浏览器打开：http://localhost:5001")
    print("按 Ctrl+C 停止服务器")
    print("=" * 50 + "\n")

    app.run(debug=True, host='127.0.0.1', port=5001)
