"""
测试项目功能模块

验证 Projects 相关的数据库操作和 API 是否正常工作
"""

from database import (
    init_database, create_project, get_all_projects, get_project_by_id,
    update_project, delete_project, add_paper, add_paper_to_project,
    get_project_papers, get_paper_projects, update_relevance_note,
    remove_paper_from_project
)

def test_projects():
    print("\n" + "=" * 60)
    print("测试项目功能模块")
    print("=" * 60)

    # 清理旧的测试数据（如果存在）
    print("\n1. 初始化数据库...")
    init_database()
    print("✓ 数据库初始化成功")

    # 测试创建项目
    print("\n2. 测试创建项目...")
    project_id = create_project(
        name="Memory account of spontaneous thought",
        start_date="2024-01-01",
        deadline="2024-06-30",
        description="探究自发思维的记忆账户理论"
    )
    print(f"✓ 创建项目成功，ID: {project_id}")

    # 测试获取项目
    print("\n3. 测试获取项目...")
    project = get_project_by_id(project_id)
    assert project is not None, "项目不存在"
    assert project['name'] == "Memory account of spontaneous thought"
    print(f"✓ 获取项目成功：{project['name']}")

    # 测试获取所有项目
    print("\n4. 测试获取所有项目...")
    all_projects = get_all_projects()
    assert len(all_projects) > 0, "项目列表为空"
    print(f"✓ 获取所有项目成功，共 {len(all_projects)} 个项目")

    # 测试更新项目
    print("\n5. 测试更新项目...")
    update_project(project_id, {
        'writing_content': '## 引言\n\n这是项目写作区的测试内容...'
    })
    updated_project = get_project_by_id(project_id)
    assert '引言' in updated_project['writing_content']
    print("✓ 更新项目成功")

    # 创建测试论文
    print("\n6. 创建测试论文...")
    paper_id = add_paper({
        'title': 'Spontaneous Thought as Unconstrained Memory',
        'authors': 'Mildner, Tamir',
        'year': 2019,
        'journal': 'Trends in Cognitive Sciences',
        'doi': '10.1016/test',
        'abstract': 'This is a test abstract...'
    })
    print(f"✓ 创建论文成功，ID: {paper_id}")

    # 测试添加论文到项目
    print("\n7. 测试添加论文到项目...")
    add_paper_to_project(paper_id, project_id, '这篇论文是项目的核心文献')
    project_papers = get_project_papers(project_id)
    assert len(project_papers) == 1, "项目论文数量不正确"
    assert project_papers[0]['relevance_note'] == '这篇论文是项目的核心文献'
    print(f"✓ 添加论文到项目成功，项目中共 {len(project_papers)} 篇论文")

    # 测试获取论文所属项目
    print("\n8. 测试获取论文所属项目...")
    paper_projects = get_paper_projects(paper_id)
    assert len(paper_projects) == 1, "论文所属项目数量不正确"
    assert paper_projects[0]['id'] == project_id
    print(f"✓ 获取论文所属项目成功，该论文属于 {len(paper_projects)} 个项目")

    # 测试更新 relevance_note
    print("\n9. 测试更新 relevance_note...")
    update_relevance_note(paper_id, project_id, '更新后的相关性说明：提供核心理论框架')
    project_papers = get_project_papers(project_id)
    assert '核心理论框架' in project_papers[0]['relevance_note']
    print("✓ 更新 relevance_note 成功")

    # 测试从项目移除论文
    print("\n10. 测试从项目移除论文...")
    remove_paper_from_project(paper_id, project_id)
    project_papers = get_project_papers(project_id)
    assert len(project_papers) == 0, "移除论文后项目论文数量应为0"
    print("✓ 从项目移除论文成功")

    # 测试删除项目
    print("\n11. 测试删除项目...")
    delete_project(project_id)
    deleted_project = get_project_by_id(project_id)
    assert deleted_project is None, "项目删除失败"
    print("✓ 删除项目成功")

    print("\n" + "=" * 60)
    print("所有测试通过！✓")
    print("=" * 60)
    print("\n项目功能模块工作正常，可以启动应用进行手动验收。")
    print("启动命令：python3 app.py")
    print("访问地址：http://localhost:5001")
    print("=" * 60 + "\n")

if __name__ == '__main__':
    test_projects()
