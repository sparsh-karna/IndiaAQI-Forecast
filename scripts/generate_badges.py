#!/usr/bin/env python3
"""
Script to initialize README badges dynamically based on project state.
"""

import subprocess
import re
from pathlib import Path

def get_python_version():
    """Get Python version from venv."""
    try:
        result = subprocess.run(
            ['python', '--version'],
            capture_output=True,
            text=True
        )
        version = re.search(r'(\d+\.\d+)', result.stdout)
        return version.group(1) if version else "3.11"
    except:
        return "3.11"

def count_files(pattern):
    """Count files matching pattern."""
    return len(list(Path('.').rglob(pattern)))

def get_repo_stats():
    """Get repository statistics."""
    stats = {
        'python_version': get_python_version(),
        'scripts_count': count_files('scripts/**/*.py'),
        'plots_count': count_files('plots/*.png'),
        'commits': get_commit_count()
    }
    return stats

def get_commit_count():
    """Get total commit count."""
    try:
        result = subprocess.run(
            ['git', 'rev-list', '--count', 'HEAD'],
            capture_output=True,
            text=True
        )
        return result.stdout.strip()
    except:
        return "N/A"

if __name__ == "__main__":
    stats = get_repo_stats()
    print("📊 Project Statistics:")
    print(f"  Python Version: {stats['python_version']}+")
    print(f"  Scripts: {stats['scripts_count']}")
    print(f"  Plots: {stats['plots_count']}")
    print(f"  Commits: {stats['commits']}")
