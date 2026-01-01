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

import questionary
from prompt_toolkit import prompt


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
                root_folder=data.get("root_folder", "~/nai"),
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
    default = "~/nai"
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
    """Show interactive project selector with fuzzy search."""
    projects = list_projects(config)

    if not projects:
        print("\nNo projects found. Let's create your first one!")
        name = prompt("Project name: ")
        if not name:
            return None
        description = prompt("Short description: ")
        return Project(name=name, description=description, path="", is_new=True)

    # Display header
    print("\n" + "="*60)
    print(f"  AI Projects ({len(projects)} total)")
    print("="*60)
    print("\nControls:")
    print("  • Type to filter projects")
    print("  • ↑/↓ arrows: Navigate")
    print("  • Enter: Select project")
    print("  • Ctrl+C: Quit")
    print()

    # Create a mapping of display text to project objects
    project_map = {}
    choices = []

    for proj in projects:
        display_text = f"{proj.name:<25} - {proj.description}"
        project_map[display_text] = proj
        choices.append(display_text)

    # Add create new project option
    create_option = "→ Create new project"
    choices.append(create_option)

    # Show interactive selector with arrow keys and type-to-filter
    try:
        result = questionary.select(
            "Select a project:",
            choices=choices,
            use_shortcuts=True,
            instruction="(Use arrow keys or type to filter)",
        ).ask()
    except (KeyboardInterrupt, EOFError):
        return None

    if result is None:
        return None

    # Check if user wants to create new project
    if result == create_option:
        name = prompt("\nProject name: ")
        if not name:
            return None
        description = prompt("Short description: ")
        return Project(name=name, description=description, path="", is_new=True)

    # Return selected project
    return project_map[result]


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
