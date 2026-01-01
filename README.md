# sai - Start AI

A command-line tool to quickly manage and launch AI project workspaces. Quickly test out ideas with Claude by organizing your projects in one place.

## Features

- **Interactive project selector** with arrow key navigation and visual selection bar
- **Real-time filtering** - type to instantly filter projects as you type
- **Quick project creation** - create and enter new projects in seconds
- **Auto git init** - new projects are automatically initialized as git repositories
- **Seamless AI CLI integration** - launches Claude CLI (or your preferred AI tool) directly in your project
- **Project metadata** - track project names and descriptions

## Installation

### Prerequisites

- Python 3.8+
- [uv](https://github.com/astral-sh/uv) - Fast Python package installer
- Claude CLI (or another AI CLI tool)

Install uv if you haven't already:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### From source

1. Clone this repository:
```bash
git clone https://github.com/yourusername/sai.git
cd sai
```

2. Install with uv:
```bash
# Install as a tool (recommended - makes 'sai' available globally)
uv tool install .
```

Or for development:
```bash
# Sync dependencies and install in development mode
uv sync
```

Then run with:
```bash
uv run sai
```

## Usage

### First Run

On first run, `sai` will ask you to set a root folder where all your AI projects will be stored (default: `~/nai`):

```bash
$ sai
Welcome to sai! Let's set up your root folder for AI projects.
Enter root folder path (default: ~/nai):
Created root folder at: /Users/you/nai
```

### Launching a Project

Simply run `sai` with no arguments to see the interactive project selector:

```bash
$ sai
```

You'll see:
```
============================================================
  AI Projects (5 total)
============================================================

Controls:
  • Type to filter projects
  • ↑/↓ arrows: Navigate
  • Enter: Select project
  • Ctrl+C: Exit

? Select a project: (Use arrow keys)
 » test-api                 - Testing new API endpoints
   react-component          - Building a new React component
   python-script            - Quick Python automation
   data-analysis            - Analyzing user data
   bug-fix                  - Fixing the login issue
   ───────────────────────────────────────────────
   → Create new project
```

### Interactive Selection

- **Type** to filter projects by name or description in real-time
- **↑/↓ arrow keys** to navigate through the list
- **Highlighted selection bar** shows your current selection
- Press **Enter** to select the highlighted project

Example - typing "api" filters the list:
```
? Select a project:
 » test-api                 - Testing new API endpoints
   ───────────────────────────────────────────────
   → Create new project
```

### Creating a New Project

To create a new project:

1. Navigate to **"→ Create new project"** at the bottom of the list
2. Press **Enter**
3. Type your project name
4. Enter a short description
5. The project folder will be created (with git initialized)
6. Claude CLI will launch in that folder

Example:
```
Select or create project: my-awesome-project
Short description: Testing a new algorithm
Created project folder: /Users/you/nai/my-awesome-project

Launching claude in my-awesome-project...
Working directory: /Users/you/nai/my-awesome-project
```

## Configuration

Configuration is stored at `~/.config/sai/config.json`:

```json
{
  "root_folder": "~/nai",
  "default_ai_cli": "claude",
  "projects": [
    {
      "name": "test-api",
      "description": "Testing new API endpoints",
      "path": "/Users/you/nai/test-api"
    }
  ]
}
```

### Customization

You can manually edit the config file to:
- Change the `root_folder` location
- Change the `default_ai_cli` (e.g., to `aider`, `cursor`, etc.)
- Edit project descriptions
- Remove old projects

## How It Works

1. **Run `sai`** - Shows interactive project selector
2. **Select or create** a project
3. **sai changes directory** to the project folder
4. **sai launches the AI CLI** (default: `claude`)
5. **You start working** immediately in that project context

The tool uses `os.execvp()` to replace its process with the AI CLI, making it feel like you just ran `cd project && claude`.

## Keyboard Shortcuts

- **Type** - Filter projects in real-time
- **↑/↓ Arrows** - Navigate through the project list
- **Enter** - Select highlighted project
- **Ctrl+C** - Exit

## Troubleshooting

### "claude command not found"

Make sure Claude CLI is installed and in your PATH. Visit: https://claude.com/claude-code

### Config file corrupted

If your config file becomes corrupted, `sai` will automatically back it up to `~/.config/sai/config.json.backup` and create a new one.

### Project folder doesn't exist

If a project's folder has been deleted, the tool will warn you and recreate it.

## Future Enhancements

- Command-line argument to directly select a project: `sai project-name`
- Edit project descriptions from the UI
- Delete/archive projects
- Per-project AI CLI configuration
- Project templates
- Recent projects quick-access list

## License

MIT License - Feel free to use and modify as needed.

## Contributing

Contributions welcome! Please feel free to submit a Pull Request.
