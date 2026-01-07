#!/usr/bin/env python3
"""
自动化测试脚本 - 测试论文笔记软件的所有核心功能

每次修改代码后运行此脚本，确保所有功能正常工作
"""

import sys
import os

# 颜色输出
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_test(msg):
    print(f"{Colors.BLUE}[测试]{Colors.END} {msg}")

def print_success(msg):
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.RED}✗ {msg}{Colors.END}")

def print_section(title):
    print(f"\n{Colors.BOLD}{'='*60}")
    print(f"{title}")
    print(f"{'='*60}{Colors.END}\n")

# ============================================================
# 测试 1: DOI 提取功能
# ============================================================
def test_doi_extraction():
    print_section("测试 1: DOI 提取功能")

    from doi_fetcher import extract_doi

    test_cases = [
        ("10.1038/nature12373", "10.1038/nature12373"),
        ("https://doi.org/10.1038/nature12373", "10.1038/nature12373"),
        ("http://dx.doi.org/10.1016/j.neuron.2011.09.006", "10.1016/j.neuron.2011.09.006"),
        ("invalid text", None),
    ]

    passed = 0
    failed = 0

    for input_text, expected in test_cases:
        result = extract_doi(input_text)
        if result == expected:
            print_success(f"'{input_text[:30]}...' -> {result}")
            passed += 1
        else:
            print_error(f"'{input_text[:30]}...' 期望: {expected}, 得到: {result}")
            failed += 1

    return passed, failed


# ============================================================
# 测试 2: 论文信息获取（包括关键词）
# ============================================================
def test_paper_info_fetching():
    print_section("测试 2: 论文信息获取（包括关键词）")

    from doi_fetcher import get_paper_from_input

    test_dois = [
        ("10.1038/nature12373", "Nature"),  # Nature 论文，应该能获取到关键词
    ]

    passed = 0
    failed = 0

    for doi, journal in test_dois:
        print_test(f"获取 {journal} 论文: {doi}")
        result = get_paper_from_input(doi)

        if result:
            checks = [
                ("标题", result.get('title')),
                ("作者", result.get('authors')),
                ("DOI", result.get('doi')),
                ("URL", result.get('url')),
            ]

            all_ok = True
            for field, value in checks:
                if value:
                    print_success(f"  {field}: {str(value)[:50]}...")
                else:
                    print_error(f"  {field}: 缺失")
                    all_ok = False

            # 关键词测试（可能为空，但不应该报错）
            keywords = result.get('keywords', '')
            if keywords:
                print_success(f"  关键词: {keywords}")
            else:
                print(f"  {Colors.YELLOW}⚠ 关键词: 未获取到（可能是期刊不支持）{Colors.END}")

            if all_ok:
                passed += 1
            else:
                failed += 1
        else:
            print_error(f"  获取失败")
            failed += 1

    return passed, failed


# ============================================================
# 测试 3: 数据库操作
# ============================================================
def test_database_operations():
    print_section("测试 3: 数据库操作")

    from database import (
        init_database, add_paper, get_all_papers,
        get_paper_by_id, update_paper, delete_paper
    )

    passed = 0
    failed = 0

    # 3.1 初始化数据库
    print_test("初始化数据库")
    try:
        init_database()
        print_success("数据库初始化成功")
        passed += 1
    except Exception as e:
        print_error(f"数据库初始化失败: {e}")
        failed += 1
        return passed, failed

    # 3.2 添加论文
    print_test("添加测试论文")
    test_paper = {
        'doi': 'TEST_DOI_123',
        'title': '测试论文标题',
        'authors': '测试作者1, 测试作者2',
        'year': 2024,
        'journal': '测试期刊',
        'abstract': '这是测试摘要',
        'keywords': '测试关键词1, 测试关键词2',
        'url': 'https://doi.org/TEST_DOI_123'
    }

    try:
        paper_id = add_paper(test_paper)
        print_success(f"添加论文成功，ID: {paper_id}")
        passed += 1
    except Exception as e:
        print_error(f"添加论文失败: {e}")
        failed += 1
        return passed, failed

    # 3.3 读取论文
    print_test("读取论文")
    try:
        paper = get_paper_by_id(paper_id)
        if paper and paper['title'] == test_paper['title']:
            print_success(f"读取论文成功: {paper['title']}")
            if paper['keywords'] == test_paper['keywords']:
                print_success(f"  关键词保存正确: {paper['keywords']}")
            else:
                print_error(f"  关键词不匹配")
            passed += 1
        else:
            print_error("读取论文失败或数据不匹配")
            failed += 1
    except Exception as e:
        print_error(f"读取论文失败: {e}")
        failed += 1

    # 3.4 更新论文
    print_test("更新论文笔记")
    try:
        update_data = {
            'reading_status': '已读',
            'importance': 5,
            'main_claim': '测试核心论点'
        }
        update_paper(paper_id, update_data)
        updated_paper = get_paper_by_id(paper_id)
        if updated_paper['main_claim'] == '测试核心论点':
            print_success("更新论文成功")
            passed += 1
        else:
            print_error("更新后数据不匹配")
            failed += 1
    except Exception as e:
        print_error(f"更新论文失败: {e}")
        failed += 1

    # 3.5 删除测试论文
    print_test("清理测试数据")
    try:
        delete_paper(paper_id)
        deleted_paper = get_paper_by_id(paper_id)
        if deleted_paper is None:
            print_success("删除论文成功")
            passed += 1
        else:
            print_error("删除论文失败")
            failed += 1
    except Exception as e:
        print_error(f"删除论文失败: {e}")
        failed += 1

    return passed, failed


# ============================================================
# 测试 4: 文件夹功能
# ============================================================
def test_folder_operations():
    print_section("测试 4: 文件夹功能")

    from database import (
        create_folder, get_all_folders, rename_folder, delete_folder
    )

    passed = 0
    failed = 0

    # 4.1 创建文件夹
    print_test("创建测试文件夹")
    try:
        folder_id = create_folder("测试文件夹")
        print_success(f"创建文件夹成功，ID: {folder_id}")
        passed += 1
    except Exception as e:
        print_error(f"创建文件夹失败: {e}")
        failed += 1
        return passed, failed

    # 4.2 获取文件夹列表
    print_test("获取文件夹列表")
    try:
        folders = get_all_folders()
        if any(f['id'] == folder_id for f in folders):
            print_success(f"找到测试文件夹")
            passed += 1
        else:
            print_error("文件夹列表中未找到测试文件夹")
            failed += 1
    except Exception as e:
        print_error(f"获取文件夹列表失败: {e}")
        failed += 1

    # 4.3 重命名文件夹
    print_test("重命名文件夹")
    try:
        rename_folder(folder_id, "重命名后的文件夹")
        print_success("重命名文件夹成功")
        passed += 1
    except Exception as e:
        print_error(f"重命名文件夹失败: {e}")
        failed += 1

    # 4.4 删除文件夹
    print_test("删除测试文件夹")
    try:
        delete_folder(folder_id)
        print_success("删除文件夹成功")
        passed += 1
    except Exception as e:
        print_error(f"删除文件夹失败: {e}")
        failed += 1

    return passed, failed


# ============================================================
# 主测试函数
# ============================================================
def main():
    print(f"\n{Colors.BOLD}{Colors.BLUE}")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║        论文笔记软件 - 自动化测试                            ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print(f"{Colors.END}\n")

    total_passed = 0
    total_failed = 0

    # 运行所有测试
    tests = [
        ("DOI 提取", test_doi_extraction),
        ("论文信息获取", test_paper_info_fetching),
        ("数据库操作", test_database_operations),
        ("文件夹功能", test_folder_operations),
    ]

    for test_name, test_func in tests:
        try:
            passed, failed = test_func()
            total_passed += passed
            total_failed += failed
        except Exception as e:
            print_error(f"{test_name} 测试出现异常: {e}")
            import traceback
            traceback.print_exc()
            total_failed += 1

    # 总结
    print_section("测试总结")
    print(f"通过: {Colors.GREEN}{total_passed}{Colors.END}")
    print(f"失败: {Colors.RED}{total_failed}{Colors.END}")
    print(f"总计: {total_passed + total_failed}")

    if total_failed == 0:
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 所有测试通过！{Colors.END}\n")
        return 0
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}⚠️  有 {total_failed} 个测试失败{Colors.END}\n")
        return 1


if __name__ == '__main__':
    sys.exit(main())
