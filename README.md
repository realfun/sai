# sai - Start AI

A command-line tool to quickly manage and launch AI project workspaces. Quickly test out ideas with Claude by organizing your projects in one place.

## Features

- **Interactive project selector** with fuzzy search
- **Quick project creation** - create and enter new projects in seconds
- **Seamless AI CLI integration** - launches Claude CLI (or your preferred AI tool) directly in your project
- **Project metadata** - track project names and descriptions
- **Tab key magic** - switch between search and new project modes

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
  • Type to search projects
  • Tab: Switch to NEW PROJECT mode
  • Enter: Select project or create new
  • Ctrl+C: Exit

------------------------------------------------------------

Available projects:
  1. test-api              - Testing new API endpoints
  2. react-component       - Building a new React component
  3. python-script         - Quick Python automation
  4. data-analysis         - Analyzing user data
  5. bug-fix               - Fixing the login issue

Select or create project:
```

### Search Mode (Default)

- **Type** to filter projects by name or description
- The list updates in real-time as you type
- Shows "N of M projects" filtered as you type
- Press **Enter** to select the first match

Example:
```
Select or create project: api█
```
Filters to show only "test-api" project.

### New Project Mode

Press **Tab** to switch to new project mode:

```
[NEW PROJECT MODE - Type name and press Enter]
Select or create project: my-new-idea█
```

In this mode:
- Type any name for your new project
- Press **Enter**
- You'll be prompted for a short description
- The project folder will be created
- Claude CLI will launch in that folder

### Creating a New Project

Two ways to create a new project:

1. **Press Tab** from the project selector, then type the name
2. **Type a name that doesn't exist** and press Enter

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

- **Type** - Search/filter projects or enter new project name
- **Tab** - Toggle between search mode and new project mode
- **Enter** - Select project or create new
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
