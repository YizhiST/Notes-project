# Project 功能实施说明

## 实施完成时间
2026-01-06

## 实施范围（P0 功能）
严格按照最小复杂度原则实现以下功能：

### ✅ P0-1 Projects 模块 CRUD
- 新增 Projects 列表页 `/projects`
- 新增项目详情页 `/projects/:id`
- 项目字段：name, start_date, deadline, description, writing_content
- 侧边栏新增 "Projects" 入口（紫色渐变突出显示）

### ✅ P0-2 Paper ↔ Project 关联（多对多）
- 一篇论文可属于多个项目
- 每个 (paper, project) 组合保存 `relevance_note`（项目透镜）
- 论文详情页新增"所属项目"多选 + relevance_note 编辑
- 项目详情页显示项目论文列表（可搜索过滤）

### ✅ P0-3 Project Writing 写作区 + 引用插入
- 写作编辑器（textarea + markdown）
- **引用插入三种入口：**
  1. 输入 `@` 自动触发引用搜索弹窗
  2. 点击"插入引用"按钮打开搜索弹窗
  3. 点击右侧 Quick Insert 侧栏的论文条目直接插入
- 引用标记格式：`[[paper:123]] Author (Year) — Title`
- 引用可点击跳转到论文详情页

### ✅ P0-4 引用内容选项
插入引用时可选择插入内容：
- A) 仅引用（默认）
- B) 引用 + 内容笔记（整段 blockquote）
- C) 引用 + 项目相关性（整段 blockquote）

### ✅ P0-5 Quick Insert 侧栏
- 项目详情页右侧显示"项目论文"侧栏
- 列出该项目所有论文（Author-Year + short title）
- 顶部搜索框（仅在项目论文内过滤）
- 点击论文直接插入引用到写作区光标处
- 每条论文右侧下拉菜单可选择插入模式

---

## 数据库变更

### 新增表
1. **projects**
   - id (PK, AUTOINCREMENT)
   - name (NOT NULL)
   - start_date (可选)
   - deadline (可选)
   - description (TEXT)
   - writing_content (TEXT)
   - created_at, updated_at

2. **paper_projects**（关联表）
   - id (PK, AUTOINCREMENT)
   - paper_id (NOT NULL, FK → papers.id ON DELETE CASCADE)
   - project_id (NOT NULL, FK → projects.id ON DELETE CASCADE)
   - relevance_note (TEXT, 项目透镜)
   - created_at, updated_at
   - UNIQUE(paper_id, project_id)

### 迁移策略
- 使用 `CREATE TABLE IF NOT EXISTS`，兼容已有数据库
- 无破坏性迁移，旧数据保持不变

---

## 后端变更

### database.py 新增函数
**项目 CRUD：**
- `create_project(name, start_date, deadline, description, writing_content)`
- `get_all_projects()`
- `get_project_by_id(project_id)`
- `update_project(project_id, project_data)`
- `delete_project(project_id)`

**论文-项目关联：**
- `add_paper_to_project(paper_id, project_id, relevance_note)` - 使用 ON CONFLICT 避免重复
- `remove_paper_from_project(paper_id, project_id)`
- `update_relevance_note(paper_id, project_id, relevance_note)`
- `get_project_papers(project_id)` - 返回项目的所有论文（含 relevance_note）
- `get_paper_projects(paper_id)` - 返回论文所属的所有项目（含 relevance_note）

### app.py 新增路由
**项目页面：**
- `GET /projects` - 项目列表页
- `POST /projects/create` - 创建项目
- `GET /projects/:id` - 项目详情页
- `POST /projects/:id/update` - 更新项目
- `POST /projects/:id/delete` - 删除项目

**项目-论文关联：**
- `POST /projects/:id/papers/add` - 添加论文到项目
- `POST /projects/:id/papers/:paper_id/remove` - 从项目移除论文
- `POST /projects/:id/papers/:paper_id/relevance` - 更新 relevance_note
- `POST /paper/:id/projects/update` - 从论文详情页更新所属项目

**API：**
- `GET /api/search-papers?q=xxx&project_id=xxx` - 搜索论文（支持全局或项目内）

### app.py 新增 Jinja 过滤器
- `first_author(authors)` - 提取第一作者
- `truncate(text, length=50)` - 截断文本

---

## 前端变更

### 新增页面
1. **templates/projects.html**
   - 项目列表
   - 创建新项目表单（可折叠）
   - 项目卡片（显示名称、日期、描述）

2. **templates/project_detail.html**（核心页面）
   - 项目信息编辑表单
   - 写作编辑器（textarea）
   - 引用插入模式选择器
   - 引用搜索弹窗（模态对话框）
   - Quick Insert 侧栏（项目论文列表）
   - 项目论文管理区（添加/移除论文）

### 修改页面
1. **templates/index.html**
   - 侧边栏顶部新增 "Projects" 入口（紫色渐变）

2. **templates/paper.html**
   - 新增"所属项目"section
   - 项目多选（checkbox）+ relevance_note 编辑
   - JavaScript 控制 relevance_note 显示/隐藏

### JavaScript 功能
**project_detail.html：**
- `openCitationModal()` / `closeCitationModal()` - 引用弹窗控制
- `searchCitations()` - 实时搜索论文（300ms 防抖）
- `insertCitation()` - 从弹窗插入引用
- `insertQuickPaper()` - 从 Quick Insert 侧栏插入
- `insertPaperRef()` - 核心插入逻辑（支持光标位置插入）
- `@` 键盘监听 - 自动打开引用弹窗
- `filterQuickPapers()` - Quick Insert 侧栏搜索过滤

**paper.html：**
- `toggleRelevanceNote(projectId)` - 控制 relevance_note 显示

---

## 引用格式规范

### 机器可解析标记
```
[[paper:123]]
```
- 统一格式，便于后续扩展（导出参考文献、检测引用网络）
- 不使用 `@paper:123`，因为与 Markdown citation key 混淆

### 人类可读显示
```
Author (Year) — Title
```
例如：`Mildner & Tamir (2019) — Spontaneous Thought as...`

### 完整插入示例
**仅引用：**
```
[[paper:123]] Mildner & Tamir (2019) — Spontaneous Thought as Unconstrained Memory
```

**引用 + 内容笔记：**
```
[[paper:123]] Mildner & Tamir (2019) — Spontaneous Thought as Unconstrained Memory

> **内容笔记：**
> 研究问题：自发思维是如何产生的？
>
> 方法：文献综述 + 理论构建
>
> 关键发现：自发思维是无约束的记忆检索过程
```

**引用 + 项目相关性：**
```
[[paper:123]] Mildner & Tamir (2019) — Spontaneous Thought as Unconstrained Memory

> **项目相关性：** 这篇论文提供了自发思维的核心理论框架，是项目的基础文献。
```

---

## 测试验证

### 自动化测试
✅ `test_projects.py` - 所有测试通过
- 项目 CRUD
- 论文-项目关联
- relevance_note 更新
- 级联删除

### 手动验收清单（P0 功能）
1. [ ] 创建项目"Memory account of spontaneous thought"
2. [ ] 编辑项目信息（name/date/description）
3. [ ] 添加论文 Mildner & Tamir (2019) 到项目
4. [ ] 编辑 relevance_note
5. [ ] 在写作区输入 `@` 触发引用搜索
6. [ ] 通过搜索弹窗插入引用
7. [ ] 点击 Quick Insert 侧栏论文直接插入
8. [ ] 插入"引用+内容笔记"
9. [ ] 插入"引用+项目相关性"
10. [ ] 验证引用可点击跳转
11. [ ] 从论文详情页管理所属项目
12. [ ] 原有论文列表/搜索/标签功能正常

---

## 已知限制（符合 P0 要求）
- ❌ **不支持：** claim cards、矩阵、图谱
- ❌ **不支持：** 复杂摘录系统（文本高亮、多 snippet 管理）
- ❌ **不支持：** 自动生成参考文献
- ❌ **不支持：** 引用网络可视化
- ✅ **插入内容：** 整段插入，不做选择性摘录
- ✅ **Quick Insert 侧栏：** 简化版菜单（prompt 选择模式，未来可优化为真正的下拉菜单）

---

## 代码质量
- ✅ 保持现有代码风格（中文注释、教育性文档）
- ✅ 无大型新依赖（仅使用 Flask 内置功能）
- ✅ 复用现有 UI 组件和 CSS 变量
- ✅ 小步增量实现，可回滚
- ✅ 向后兼容（旧数据不丢失）

---

## 关键文件清单

### 后端
- `database.py` - 新增 120+ 行（projects 表、paper_projects 表、9 个新函数）
- `app.py` - 新增 200+ 行（10 个新路由、2 个过滤器、项目关联逻辑）

### 前端
- `templates/projects.html` - 新建（120 行）
- `templates/project_detail.html` - 新建（420 行，含 JS）
- `templates/paper.html` - 修改（新增 50 行：项目多选 + JS）
- `templates/index.html` - 修改（新增 5 行：Projects 入口）

### 测试
- `test_projects.py` - 新建（120 行）

---

## 启动验收
```bash
cd "/Users/liyizhi/Documents/Claude Code/笔记软件"
python3 app.py
```
访问：http://localhost:5001

---

## 下一步优化建议（超出 P0，仅记录）
- [ ] Quick Insert 侧栏下拉菜单改为真正的 dropdown（当前是 prompt）
- [ ] 写作区支持 Markdown 预览模式
- [ ] 引用标记在写作区显示为彩色 badge（当前是纯文本）
- [ ] 项目列表页添加搜索和排序
- [ ] 项目-论文关联统计（每个项目包含多少篇论文）
- [ ] 导出功能（将写作区内容导出为 Markdown 文件）
