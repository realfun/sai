#!/usr/bin/env python3
"""
sai - Start AI
A CLI tool to quickly manage and launch AI project workspaces.
"""

import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from prompt_toolkit import prompt, Application
from prompt_toolkit.buffer import Buffer
from prompt_toolkit.document import Document
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout, HSplit, Window, FormattedTextControl
from prompt_toolkit.formatted_text import FormattedText, HTML
from prompt_toolkit.application import get_app


# Configuration file path
CONFIG_DIR = Path.home() / ".config" / "sai"
CONFIG_FILE = CONFIG_DIR / "config.json"


@dataclass
class Project:
    """Represents a project workspace."""
    name: str
    description: str
    path: str
    is_new: bool = False


@dataclass
class Config:
    """Application configuration."""
    root_folder: str
    default_ai_cli: str
    projects: List[dict]

    def to_dict(self):
        """Convert config to dictionary."""
        return {
            "root_folder": self.root_folder,
            "default_ai_cli": self.default_ai_cli,
            "projects": self.projects
        }


def ensure_config_exists() -> Config:
    """Ensure configuration file exists and return config."""
    # Create config directory if it doesn't exist
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    if CONFIG_FILE.exists():
        # Load existing config
        try:
            with open(CONFIG_FILE, 'r') as f:
                data = json.load(f)
            return Config(
                root_folder=data.get("root_folder", "~/sai"),
                default_ai_cli=data.get("default_ai_cli", "claude"),
                projects=data.get("projects", [])
            )
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not read config file ({e}). Creating new config.")
            # Backup corrupted config
            backup_path = CONFIG_FILE.with_suffix('.json.backup')
            if CONFIG_FILE.exists():
                CONFIG_FILE.rename(backup_path)
                print(f"Backed up old config to {backup_path}")

    # Create default config
    root_folder = prompt_for_root_folder()
    config = Config(
        root_folder=root_folder,
        default_ai_cli="claude",
        projects=[]
    )
    save_config(config)
    return config


def prompt_for_root_folder() -> str:
    """Prompt user for root folder location."""
    print("Welcome to sai! Let's set up your root folder for AI projects.")
    default = "~/sai"
    root = prompt(f"Enter root folder path (default: {default}): ", default=default)

    # Expand and create the directory
    expanded_path = Path(root).expanduser()
    expanded_path.mkdir(parents=True, exist_ok=True)
    print(f"Created root folder at: {expanded_path}")

    return root


def save_config(config: Config):
    """Save configuration to file."""
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config.to_dict(), f, indent=2)


def list_projects(config: Config) -> List[Project]:
    """Get list of all projects from config."""
    projects = []
    for proj_data in config.projects:
        projects.append(Project(
            name=proj_data["name"],
            description=proj_data["description"],
            path=proj_data["path"]
        ))
    return projects


def add_project(config: Config, name: str, description: str, path: str):
    """Add a new project to config."""
    config.projects.append({
        "name": name,
        "description": description,
        "path": path
    })


def create_project(config: Config, name: str, description: str) -> Project:
    """Create a new project folder and add to config."""
    # Create full path
    root = Path(config.root_folder).expanduser()
    project_path = root / name

    # Create directory
    project_path.mkdir(parents=True, exist_ok=True)
    print(f"Created project folder: {project_path}")

    # Initialize git repository if not already initialized
    git_dir = project_path / ".git"
    if not git_dir.exists():
        try:
            subprocess.run(
                ["git", "init"],
                cwd=project_path,
                check=True,
                capture_output=True,
                text=True
            )
            print(f"Initialized git repository in {project_path}")
        except subprocess.CalledProcessError as e:
            print(f"Warning: Could not initialize git repository: {e}")
        except FileNotFoundError:
            print("Warning: git command not found. Skipping git initialization.")

    # Add to config
    add_project(config, name, description, str(project_path))
    save_config(config)

    return Project(name=name, description=description, path=str(project_path))


def show_project_selector(config: Config) -> Optional[Project]:
    """Show interactive project selector with fuzzy search and highlighting."""
    projects = list_projects(config)

    if not projects:
        print("\nNo projects found. Let's create your first one!")
        name = prompt("Project name: ")
        if not name:
            return None
        description = prompt("Short description: ")
        return Project(name=name, description=description, path="", is_new=True)

    # Add "Create new project" option
    all_items = projects + [Project(name="→ Create new project", description="", path="", is_new=True)]

    # State
    selected_index = len(all_items) - 1  # Start with last item selected
    search_text = ""
    selected_project = [None]  # Use list to allow modification in nested function

    def matches_search(project: Project, search: str) -> bool:
        """Check if project matches search text."""
        if not search:
            return True
        search_lower = search.lower()
        return search_lower in project.name.lower() or search_lower in project.description.lower()

    def highlight_match(text: str, search: str) -> FormattedText:
        """Return formatted text with matching parts highlighted."""
        if not search or not text:
            return FormattedText([('', text)])

        result = []
        text_lower = text.lower()
        search_lower = search.lower()
        last_pos = 0

        pos = text_lower.find(search_lower)
        while pos != -1:
            # Add text before match
            if pos > last_pos:
                result.append(('', text[last_pos:pos]))
            # Add matched text with highlighting
            result.append(('bg:#ffff00 #000000', text[pos:pos+len(search)]))
            last_pos = pos + len(search)
            pos = text_lower.find(search_lower, last_pos)

        # Add remaining text
        if last_pos < len(text):
            result.append(('', text[last_pos:]))

        return FormattedText(result)

    def get_formatted_items():
        """Get formatted text for all items."""
        nonlocal selected_index
        filtered = [(i, p) for i, p in enumerate(all_items) if matches_search(p, search_text)]

        # Adjust selected_index if needed
        if filtered and selected_index >= len(all_items):
            selected_index = len(all_items) - 1

        lines = []
        lines.append(('', '\n'))
        lines.append(('bold', f"  Projects ({len(projects)} total)"))
        lines.append(('', '\n'))
        lines.append(('', f"  Search: {search_text}"))
        lines.append(('', '\n'))
        lines.append(('', '  ↑/↓: Navigate  Enter: Select  Ctrl+C: Quit'))
        lines.append(('', '\n\n'))

        if not filtered:
            lines.append(('', '  No matches found\n'))
            return FormattedText(lines)

        for idx, (orig_idx, proj) in enumerate(filtered):
            is_selected = orig_idx == selected_index
            prefix = '  > ' if is_selected else '    '

            # Format project name and description with highlighting
            name_formatted = highlight_match(proj.name, search_text)
            desc_formatted = highlight_match(proj.description, search_text) if proj.description else FormattedText([('', '')])

            # Apply background to entire line if selected
            if is_selected:
                line_parts = [('bg:#5f87af #ffffff', prefix)]
                for style, text in name_formatted:
                    if 'bg:#ffff00' in style:
                        # Keep search highlight
                        line_parts.append((style, text))
                    else:
                        line_parts.append(('bg:#5f87af #ffffff', text))

                if proj.description:
                    line_parts.append(('bg:#5f87af #ffffff', ' - '))
                    for style, text in desc_formatted:
                        if 'bg:#ffff00' in style:
                            line_parts.append((style, text))
                        else:
                            line_parts.append(('bg:#5f87af #ffffff', text))

                line_parts.append(('', '\n'))
                lines.extend(line_parts)
            else:
                line_parts = [('', prefix)]
                line_parts.extend(name_formatted)
                if proj.description:
                    line_parts.append(('', ' - '))
                    line_parts.extend(desc_formatted)
                line_parts.append(('', '\n'))
                lines.extend(line_parts)

        return FormattedText(lines)

    # Create control and window
    text_control = FormattedTextControl(text=get_formatted_items, focusable=True)
    main_window = Window(content=text_control, wrap_lines=True)

    # Key bindings
    kb = KeyBindings()

    @kb.add('up')
    def move_up(event):
        nonlocal selected_index
        filtered = [i for i, p in enumerate(all_items) if matches_search(p, search_text)]
        if filtered:
            current_pos = filtered.index(selected_index) if selected_index in filtered else 0
            if current_pos > 0:
                selected_index = filtered[current_pos - 1]

    @kb.add('down')
    def move_down(event):
        nonlocal selected_index
        filtered = [i for i, p in enumerate(all_items) if matches_search(p, search_text)]
        if filtered:
            current_pos = filtered.index(selected_index) if selected_index in filtered else 0
            if current_pos < len(filtered) - 1:
                selected_index = filtered[current_pos + 1]

    @kb.add('enter')
    def select_item(event):
        selected_project[0] = all_items[selected_index]
        event.app.exit()

    @kb.add('c-c')
    @kb.add('escape')
    def quit_app(event):
        event.app.exit()

    @kb.add('backspace')
    def handle_backspace(event):
        nonlocal search_text, selected_index
        if search_text:
            search_text = search_text[:-1]
            # Reset to last item if search is cleared
            if not search_text:
                selected_index = len(all_items) - 1

    # Handle regular character input
    for char in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -_':
        @kb.add(char)
        def handle_char(event, c=char):
            nonlocal search_text, selected_index
            search_text += c
            # Move to first match
            filtered = [i for i, p in enumerate(all_items) if matches_search(p, search_text)]
            if filtered:
                selected_index = filtered[0]

    # Create application
    app = Application(
        layout=Layout(main_window),
        key_bindings=kb,
        full_screen=False,
    )

    # Run application
    try:
        app.run()
    except (KeyboardInterrupt, EOFError):
        return None

    if selected_project[0] is None:
        return None

    # Check if user wants to create new project
    if selected_project[0].is_new and selected_project[0].name == "→ Create new project":
        print("\n")
        name = prompt("Project name: ")
        if not name:
            return None
        description = prompt("Short description: ")
        return Project(name=name, description=description, path="", is_new=True)

    return selected_project[0]


def launch_ai_cli(project: Project, ai_cli: str):
    """Launch AI CLI in the project directory."""
    # Change to project directory
    try:
        os.chdir(project.path)
    except (FileNotFoundError, NotADirectoryError) as e:
        print(f"Error: Could not enter project directory: {e}")
        print(f"Path: {project.path}")
        sys.exit(1)

    print(f"\nLaunching {ai_cli} in {project.name}...")
    print(f"Working directory: {project.path}\n")

    # Try to exec the AI CLI
    try:
        os.execvp(ai_cli, [ai_cli])
    except FileNotFoundError:
        print(f"Error: '{ai_cli}' command not found.")
        print(f"\nMake sure '{ai_cli}' is installed and in your PATH.")
        print("To install Claude CLI, visit: https://claude.com/claude-code")
        sys.exit(1)


def main():
    """Main entry point."""
    try:
        # Load/initialize config
        config = ensure_config_exists()

        # Show project selector (no command-line args support yet)
        project = show_project_selector(config)

        if project is None:
            print("\nExiting...")
            return

        # Create new project if needed
        if project.is_new:
            project = create_project(config, project.name, project.description)

        # Launch AI CLI
        launch_ai_cli(project, config.default_ai_cli)

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
