# CLAUDE.MD - Project Context for AI Assistants

## Project Overview

This is a **Flask-based academic paper notes management system** (论文笔记软件) that helps researchers organize and annotate academic papers using DOI lookups.

**Primary Purpose**: Web application for managing academic paper notes with folder organization, DOI-based metadata fetching, and structured note-taking capabilities.

**Tech Stack**:
- Backend: Flask (Python web framework)
- Database: SQLite (papers.db)
- Frontend: HTML templates with Jinja2
- APIs: CrossRef API for paper metadata, web scraping for keywords

## Project Structure

```
笔记软件/
├── app.py              # Main Flask application and route handlers
├── database.py         # Database operations and models
├── doi_fetcher.py      # DOI extraction and paper metadata fetching
├── papers.db           # SQLite database
├── test_all.py         # Automated test suite
├── run_app.py          # Application launcher script
├── templates/          # HTML templates (Jinja2)
├── static/             # CSS, JavaScript, images
└── README_测试.md      # Testing documentation (Chinese)
```

## Core Functionality

### 1. Paper Management (`database.py`)
- **CRUD Operations**: Add, read, update, delete papers
- **Folder Organization**: Create folders, move papers between folders
- **Search**: Full-text search across paper metadata and notes
- **Data Structure**: Papers include metadata (title, authors, DOI, journal, year, abstract, keywords) and structured notes

### 2. DOI Processing (`doi_fetcher.py`)
- **DOI Extraction**: Supports multiple formats
  - Pure DOI: `10.1234/example`
  - DOI.org links: `https://doi.org/10.1234/example`
  - dx.doi.org links: `https://dx.doi.org/10.1234/example`
- **Metadata Fetching**:
  - Primary: CrossRef API for bibliographic data
  - Fallback: Web scraping for keywords when API unavailable
- **Error Handling**: Graceful degradation when metadata unavailable

### 3. Web Interface (`app.py`)
**Routes**:
- `/` - Home page with paper list and search
- `/add` - Add new paper via DOI
- `/paper/<id>` - Paper detail and notes editor
- `/paper/<id>/update` - Update paper notes (POST)
- `/paper/<id>/delete` - Delete paper (POST)
- `/folder/*` - Folder management endpoints
- `/api/fetch-doi` - JSON API for DOI lookup

### 4. Note Structure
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
python3 test_all.py
```

**Test Coverage**:
- DOI extraction and format recognition
- Paper metadata fetching (CrossRef + web scraping)
- Database operations (CRUD for papers and folders)
- Keyword storage and retrieval

### Database Initialization
Database is auto-initialized on first run via `init_database()` in `app.py:243`

## Important Implementation Details

### Database Schema
- **papers** table: Core paper metadata and notes
- **folders** table: Folder organization
- Foreign key: `papers.folder_id` → `folders.id`

### External Dependencies
- CrossRef API: No authentication required for basic queries
- Web scraping: BeautifulSoup4 for keyword extraction fallback
- Flask framework components: render_template, request, redirect, jsonify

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

### Debugging
- Flask debug mode enabled: Auto-reload on code changes
- Test suite available: `python3 test_all.py`
- Database inspection: SQLite browser or command-line tools

### Database Modifications
When adding new fields:
1. Update table schema in `init_database()`
2. Update `add_paper()` and `update_paper()` functions
3. Update HTML templates to display/edit new fields
4. Add test cases in `test_all.py`

## Known Limitations

- Single-user application (no authentication)
- Local-only access (127.0.0.1)
- Dependency on external APIs (CrossRef) for metadata
- Some journals may not provide keywords via web scraping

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
2. Run `python3 test_all.py` after changes
3. Follow the three-layer architecture (web/data/integration)
4. Preserve educational code comments
5. Test with network connectivity for DOI fetching features
