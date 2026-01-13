# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Academic Paper Notes Management System** (论文笔记软件) - A Flask-based web application for researchers to organize academic papers, create research projects, and write with integrated citations.

**Tech Stack:**
- Backend: Flask (Python web framework)
- Database: SQLite (papers.db)
- Frontend: HTML/CSS/JavaScript with Jinja2 templates
- External APIs: CrossRef API for paper metadata

**Key Features:**
- DOI-based paper metadata fetching
- Folder organization for papers
- Project management with writing workspace
- Many-to-many paper-project relationships
- Citation insertion with @ trigger in writing area
- Quick Insert sidebar for rapid citation insertion

## Project Structure

```
笔记软件/                    # Main application directory
├── app.py                   # Flask routes and application logic
├── database.py              # Database operations (SQLite)
├── doi_fetcher.py           # DOI extraction and metadata fetching
├── papers.db                # SQLite database file
├── run_app.py               # Application launcher with pywebview
├── test_all.py              # Comprehensive test suite
├── test_projects.py         # Projects feature test suite
├── templates/               # HTML templates (Jinja2)
│   ├── index.html           # Paper list and search
│   ├── paper.html           # Paper detail and notes
│   ├── projects.html        # Projects list
│   └── project_detail.html  # Project writing workspace
└── static/
    └── style.css            # Application styles
```

## Development Commands

### Running the Application
```bash
cd "笔记软件"
python3 app.py
# Access at: http://localhost:5001

# Alternative: Run with native window wrapper
python3 run_app.py
```

### Testing
```bash
# Run all tests
python3 test_all.py

# Run projects-specific tests
python3 test_projects.py
```

## Core Architecture

### Three-Layer Design
1. **Web Layer** (`app.py`): Route handlers, request/response processing
2. **Data Layer** (`database.py`): All database operations, CRUD functions
3. **Integration Layer** (`doi_fetcher.py`): External API calls and web scraping

### Database Schema

**papers** - Core paper metadata and notes
- Metadata: title, authors, DOI, journal, year, abstract, keywords
- Notes: content_notes, argument_reconstruction, personal_insights
- Organization: folder_id (FK to folders), tags, rating, reading_status

**folders** - Paper organization
- Fields: name, icon (emoji), color

**projects** - Research projects with writing workspace
- Core: name, icon, start_date, deadline, description
- Writing: writing_content (markdown), writing_core_summary, writing_claims, writing_outline
- Timestamps: created_at, updated_at

**paper_projects** - Many-to-many relationship table
- Links: paper_id (FK), project_id (FK)
- Context: relevance_note (project-specific perspective on paper)
- Constraint: UNIQUE(paper_id, project_id)

### Key Routes

**Papers:**
- `GET /` - Home page with paper list, search, and folder filter
- `GET /add` - Add new paper form
- `POST /api/fetch-doi` - Fetch paper metadata from DOI
- `GET /paper/<id>` - Paper detail and notes editor
- `POST /paper/<id>/update` - Update paper notes
- `POST /paper/<id>/delete` - Delete paper

**Projects:**
- `GET /projects` - Projects list
- `POST /projects/create` - Create new project
- `GET /projects/<id>` - Project detail with writing workspace
- `POST /projects/<id>/update` - Update project
- `POST /projects/<id>/delete` - Delete project
- `POST /projects/<id>/papers/add` - Add paper to project
- `POST /projects/<id>/papers/<paper_id>/remove` - Remove paper from project
- `POST /projects/<id>/papers/<paper_id>/relevance` - Update relevance_note

**API:**
- `GET /api/search-papers?q=<query>&project_id=<id>` - Search papers (global or project-scoped)

## Projects Feature Architecture

### Citation Insertion Workflow

**Three Entry Points:**
1. Type `@` in writing area → Auto-trigger citation search modal
2. Click "插入引用" button → Open citation search modal
3. Click paper in Quick Insert sidebar → Direct insertion at cursor

**Citation Format:**
```
[[paper:123]] Author (Year) — Title
```
- Machine-readable: `[[paper:123]]` for future export/analysis
- Human-readable: Author, year, and title display

**Insertion Modes:**
- **A) Citation only** (default)
- **B) Citation + Content Notes** (blockquote with research question, methods, findings)
- **C) Citation + Relevance Note** (blockquote with project-specific perspective)

### Many-to-Many Relationships

Papers and Projects have a many-to-many relationship:
- One paper can belong to multiple projects
- One project can contain multiple papers
- Each (paper, project) pair has a unique `relevance_note` (project lens)

**Managing Relationships:**
- From paper detail page: Multi-select projects, edit relevance notes
- From project detail page: Add papers, view project-specific relevance notes

## Important Implementation Details

### DOI Processing
Supports multiple DOI formats:
- Pure DOI: `10.1234/example`
- DOI.org link: `https://doi.org/10.1234/example`
- dx.doi.org link: `https://dx.doi.org/10.1234/example`

Metadata fetching hierarchy:
1. CrossRef API (primary, no auth required)
2. Web scraping for keywords (fallback)
3. Graceful degradation if unavailable

### Jinja2 Custom Filters
Defined in `app.py`:
- `first_author` - Extract first author from comma-separated list
- `truncate` - Truncate text to specified length

### Configuration
- Port: 5001 (hardcoded in `app.py`)
- Host: 127.0.0.1 (localhost only)
- Debug mode: Enabled in development
- Database: Auto-initializes on first run

### Language Considerations
- Code comments: Chinese (for educational accessibility)
- UI text: Chinese
- Database field names: English
- Citation format: English (Author-Year style)

## Common Development Tasks

### Adding a New Paper Field
1. Update schema in `database.py::init_database()`
2. Modify `add_paper()` and `update_paper()` functions
3. Update `templates/paper.html` to display/edit field
4. Add test cases in `test_all.py`

### Adding a New Project Field
1. Update projects table schema in `database.py::init_database()`
2. Add migration with `ALTER TABLE` + try/except (for backward compatibility)
3. Update `create_project()` and `update_project()` functions
4. Update `templates/project_detail.html`

### Debugging Database Issues
```bash
# Direct SQLite inspection
sqlite3 笔记软件/papers.db
sqlite> .tables
sqlite> .schema projects
sqlite> SELECT * FROM paper_projects;
```

### Testing After Changes
Always run after code modifications:
```bash
python3 test_all.py      # Tests papers, folders, DOI fetching
python3 test_projects.py # Tests projects and relationships
```

## Known Limitations

- Single-user application (no authentication/authorization)
- Local-only access (not designed for network deployment)
- Dependent on CrossRef API availability
- Some journals may not provide keywords via web scraping
- Writing area uses textarea (not a rich Markdown editor)
- Quick Insert mode selection uses prompt (not dropdown UI)

## Dependencies

**Required:**
- Flask - Web framework
- pywebview - Native window wrapper (used in `run_app.py`)

**Standard Library (no installation needed):**
- sqlite3 - Database
- urllib - HTTP requests
- json - JSON parsing
- re - Regular expressions
- ssl - HTTPS handling
- html.parser - HTML parsing for keywords

**Install Flask and pywebview:**
```bash
pip3 install flask pywebview
```

## Testing Philosophy

- Green ✓: Test passed
- Red ✗: Test failed
- Yellow ⚠: Warning (functional but with notices)

Tests automatically clean up temporary data. Network tests require internet connectivity.

## Code Style Guidelines

1. **Comments:** Write explanatory Chinese comments for educational purposes
2. **Separation of Concerns:** Keep web/data/integration layers distinct
3. **Error Handling:** Graceful degradation for network failures
4. **Database:** Use parameterized queries (防止 SQL 注入)
5. **Migrations:** Use `CREATE TABLE IF NOT EXISTS` and `ALTER TABLE` with try/except

## Quick Reference

**Add paper via DOI:**
1. Navigate to `/add`
2. Paste DOI (any format)
3. Click "获取论文信息"
4. Auto-fills metadata

**Create research project:**
1. Navigate to `/projects`
2. Click "创建新项目"
3. Fill name, deadline, description
4. Access writing workspace at `/projects/<id>`

**Insert citations in project:**
1. Type `@` in writing area → Search modal opens
2. Type search query (author/title)
3. Click paper → Citation inserts at cursor
4. Or click paper in Quick Insert sidebar

**Manage paper-project relationships:**
- From paper page: Select multiple projects, add relevance notes
- From project page: Add papers, view/edit relevance notes

---

**For AI Assistants working on this codebase:**
- Maintain Chinese comments and UI text
- Run both test suites after changes
- Follow three-layer architecture (web/data/integration)
- Use `CREATE TABLE IF NOT EXISTS` for schema changes
- Add `ALTER TABLE` migrations with try/except for backward compatibility
- Test with real DOIs to verify external API integration
