# CLAUDE.MD - Project Context for AI Assistants

## Project Overview

This is a **Flask-based academic paper notes management system** (论文笔记软件) that helps researchers organize and annotate academic papers using DOI lookups, create research projects, and write with integrated citations.

**Primary Purpose**: Web application for managing academic paper notes with folder organization, DOI-based metadata fetching, structured note-taking, project management, and citation-integrated writing workspace.

**Tech Stack**:
- Backend: Flask (Python web framework)
- Database: SQLite (papers.db)
- Frontend: HTML templates with Jinja2, JavaScript for interactive features
- APIs: CrossRef API for paper metadata, web scraping for keywords

## Project Structure

```
笔记软件/
├── app.py              # Main Flask application and route handlers
├── database.py         # Database operations and models
├── doi_fetcher.py      # DOI extraction and paper metadata fetching
├── papers.db           # SQLite database
├── test_all.py         # Automated test suite
├── test_projects.py    # Projects feature test suite
├── run_app.py          # Application launcher script
├── templates/          # HTML templates (Jinja2)
│   ├── index.html      # Paper list with search and folder navigation
│   ├── paper.html      # Paper detail and notes editor
│   ├── projects.html   # Projects list and creation
│   └── project_detail.html # Project writing workspace with citations
├── static/             # CSS, JavaScript, images
└── *.md                # Documentation files
```

## Core Functionality

### 1. Paper Management (`database.py`)
- **CRUD Operations**: Add, read, update, delete papers
- **Folder Organization**: Create folders, move papers between folders
- **Search**: Full-text search across paper metadata and notes
- **Data Structure**: Papers include metadata (title, authors, DOI, journal, year, abstract, keywords) and structured notes
- **Project Relationships**: Many-to-many relationships with projects, each with project-specific relevance notes

### 2. Project Management (`database.py`, `app.py`)
- **CRUD Operations**: Create, read, update, delete research projects
- **Writing Workspace**: Markdown-based writing area with citation insertion
- **Citation System**: Three insertion methods - @ trigger, button, and Quick Insert sidebar
- **Paper-Project Links**: Many-to-many relationships with relevance notes (project lens on papers)
- **Project Fields**: name, icon, start_date, deadline, description, writing_content, writing_core_summary, writing_claims, writing_outline

### 3. DOI Processing (`doi_fetcher.py`)
- **DOI Extraction**: Supports multiple formats
  - Pure DOI: `10.1234/example`
  - DOI.org links: `https://doi.org/10.1234/example`
  - dx.doi.org links: `https://dx.doi.org/10.1234/example`
- **Metadata Fetching**:
  - Primary: CrossRef API for bibliographic data
  - Fallback: Web scraping for keywords when API unavailable
- **Error Handling**: Graceful degradation when metadata unavailable

### 4. Web Interface (`app.py`)
**Paper Routes**:
- `/` - Home page with paper list and search
- `/add` - Add new paper via DOI
- `/paper/<id>` - Paper detail and notes editor
- `/paper/<id>/update` - Update paper notes (POST)
- `/paper/<id>/delete` - Delete paper (POST)
- `/paper/<id>/projects/update` - Update paper's project memberships (POST)
- `/folder/*` - Folder management endpoints

**Project Routes**:
- `/projects` - Projects list page
- `POST /projects/create` - Create new project
- `/projects/<id>` - Project detail with writing workspace
- `POST /projects/<id>/update` - Update project
- `POST /projects/<id>/delete` - Delete project
- `POST /projects/<id>/papers/add` - Add paper to project
- `POST /projects/<id>/papers/<paper_id>/remove` - Remove paper from project
- `POST /projects/<id>/papers/<paper_id>/relevance` - Update relevance note

**API Routes**:
- `/api/fetch-doi` - JSON API for DOI lookup
- `/api/search-papers?q=<query>&project_id=<id>` - Search papers (global or project-scoped)

### 5. Citation System (Project Writing)
**Insertion Methods**:
1. Type `@` in writing area → Auto-trigger citation search modal
2. Click "插入引用" button → Open citation search modal
3. Click paper in Quick Insert sidebar → Direct insertion at cursor

**Citation Format**:
```
[[paper:123]] Author (Year) — Title
```
- Machine-readable marker: `[[paper:123]]` for future export/analysis
- Human-readable display: First author, year, title

**Insertion Modes**:
- **Citation only** (default)
- **Citation + Content Notes** (blockquote with research question, methods, findings)
- **Citation + Relevance Note** (blockquote with project-specific perspective)

### 6. Note Structure
Papers support structured note-taking:
- **Content Notes**: Research question, methodology, core excerpts, key findings
- **Argument Reconstruction**: Main claim, premises, evidence, reasoning, limitations
- **Personal Insights**: Reflections, questions, related papers
- **Metadata**: Reading status, importance rating, tags

## Development Workflow

### Running the Application
```bash
python3 run_app.py
# or
python3 app.py
```
Access at: `http://localhost:5001`

### Testing
```bash
# Run all tests (papers, folders, DOI fetching)
python3 test_all.py

# Run projects-specific tests (projects, paper-project relationships)
python3 test_projects.py
```

**Test Coverage**:
- DOI extraction and format recognition
- Paper metadata fetching (CrossRef + web scraping)
- Database operations (CRUD for papers, folders, projects)
- Keyword storage and retrieval
- Project CRUD operations
- Many-to-many paper-project relationships
- Relevance note updates
- Cascade delete behavior

### Database Initialization
Database is auto-initialized on first run via `init_database()` in `app.py:243`

## Important Implementation Details

### Database Schema
- **papers** table: Core paper metadata and notes
- **folders** table: Folder organization
- **projects** table: Research projects with writing workspace
- **paper_projects** table: Many-to-many relationship with relevance notes
- Foreign keys:
  - `papers.folder_id` → `folders.id`
  - `paper_projects.paper_id` → `papers.id` (CASCADE DELETE)
  - `paper_projects.project_id` → `projects.id` (CASCADE DELETE)

### External Dependencies
- Flask: Web framework (required installation)
- pywebview: Native window wrapper for run_app.py (optional)
- CrossRef API: No authentication required for basic queries
- Standard library: urllib, json, sqlite3, re, html.parser (no installation needed)

### Configuration
- **Port**: 5001 (configured in `app.py:255`)
- **Host**: 127.0.0.1 (localhost only)
- **Debug Mode**: Enabled in development

## Code Architecture Principles

1. **Separation of Concerns**:
   - `app.py`: Web layer (routes, request handling)
   - `database.py`: Data layer (database operations)
   - `doi_fetcher.py`: External integration (API calls)

2. **Extensive Comments**: Code includes Chinese comments for educational purposes

3. **Error Handling**: Graceful degradation for network failures and missing data

## Common Tasks

### Adding New Features
- New routes → `app.py`
- New database fields → `database.py` (update schema + CRUD functions)
- New metadata sources → `doi_fetcher.py`
- New UI elements → `templates/` directory
- New JavaScript interactions → inline `<script>` in templates

### Adding Custom Jinja Filters
Custom filters are defined in `app.py`:
- `@app.template_filter('filter_name')` decorator
- Current filters: `first_author`, `truncate`

### Debugging
- Flask debug mode enabled: Auto-reload on code changes
- Test suites available: `python3 test_all.py` and `python3 test_projects.py`
- Database inspection: `sqlite3 papers.db` → `.tables`, `.schema`, `SELECT` queries
- Browser console: Check for JavaScript errors in citation system
- Flask logs: Check terminal output for route errors

### Database Modifications
When adding new fields to existing tables:
1. Update table schema in `init_database()` with `CREATE TABLE IF NOT EXISTS`
2. Add migration code with `ALTER TABLE` wrapped in try/except (backward compatibility)
3. Update relevant CRUD functions (e.g., `add_paper()`, `update_project()`)
4. Update HTML templates to display/edit new fields
5. Add test cases in appropriate test file

**Migration Pattern**:
```python
try:
    cursor.execute('ALTER TABLE table_name ADD COLUMN new_field TEXT')
except sqlite3.OperationalError:
    pass  # Field already exists
```

## Known Limitations

- Single-user application (no authentication/authorization)
- Local-only access (127.0.0.1, not designed for network deployment)
- Dependency on external APIs (CrossRef) for metadata
- Some journals may not provide keywords via web scraping
- Writing area uses textarea (not a rich Markdown editor with preview)
- Quick Insert mode selection uses prompt (not dropdown UI)
- Citation links in writing area are plain text (not rendered as clickable badges)

## Language Note

Code comments and documentation are primarily in **Chinese** for educational accessibility. User-facing messages are also in Chinese.

## Testing Philosophy

Automated testing ensures reliability after code changes:
- Green ✓: Test passed
- Red ✗: Test failed
- Yellow ⚠: Warning (functional but with notices)

Tests automatically clean up temporary data.

---

**For AI Assistants**: When modifying this project:
1. Maintain Chinese language in comments and UI
2. Run both test suites after changes: `python3 test_all.py` and `python3 test_projects.py`
3. Follow the three-layer architecture (web/data/integration)
4. Preserve educational code comments
5. Test with network connectivity for DOI fetching features
6. Use `CREATE TABLE IF NOT EXISTS` and `ALTER TABLE` migrations with try/except for backward compatibility
7. Test citation insertion workflow when modifying projects feature
8. Maintain citation format: `[[paper:ID]] Author (Year) — Title`
