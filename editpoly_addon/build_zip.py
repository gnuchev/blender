#!/usr/bin/env python3
"""
Build script for EditPoly Modifier addon.

Creates a distributable ZIP file that can be installed in Blender via:
  - Blender 4.2+: Edit > Preferences > Get Extensions > Install from Disk
  - Blender 3.x-4.1: Edit > Preferences > Add-ons > Install

Usage:
    python build_zip.py
    python build_zip.py --output ~/Desktop/editpoly_modifier.zip
    python build_zip.py --version 1.2.0

The ZIP file is structured so Blender can install it directly:
    editpoly_modifier/
        __init__.py
        blender_manifest.toml
        preferences.py
        modifier.py
        operators.py
        keymap.py
        ui.py
"""

import argparse
import os
import re
import sys
import zipfile
from pathlib import Path

ADDON_DIR = "editpoly_modifier"

# Files to include in the ZIP (relative to the addon directory)
INCLUDE_FILES = [
    "__init__.py",
    "blender_manifest.toml",
    "preferences.py",
    "modifier.py",
    "operators.py",
    "keymap.py",
    "ui.py",
]

# Files to explicitly exclude (compiled caches, dev files, etc.)
EXCLUDE_PATTERNS = [
    "__pycache__",
    "*.pyc",
    "*.pyo",
    ".DS_Store",
    "Thumbs.db",
    ".git",
    ".gitignore",
]


def update_version(addon_dir: Path, version: str):
    """Update version in both __init__.py and blender_manifest.toml."""
    parts = version.split(".")
    if len(parts) != 3:
        print(f"Error: Version must be in X.Y.Z format, got '{version}'")
        sys.exit(1)

    major, minor, patch = parts

    # Update __init__.py bl_info version
    init_path = addon_dir / "__init__.py"
    content = init_path.read_text()
    content = re.sub(
        r'"version":\s*\(\d+,\s*\d+,\s*\d+\)',
        f'"version": ({major}, {minor}, {patch})',
        content,
    )
    init_path.write_text(content)

    # Update blender_manifest.toml version
    manifest_path = addon_dir / "blender_manifest.toml"
    content = manifest_path.read_text()
    content = re.sub(
        r'version\s*=\s*"[\d.]+"',
        f'version = "{version}"',
        content,
    )
    manifest_path.write_text(content)

    print(f"Updated version to {version}")


def build_zip(addon_dir: Path, output_path: Path):
    """Build the distributable ZIP file."""
    print(f"Building ZIP: {output_path}")

    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for filename in INCLUDE_FILES:
            filepath = addon_dir / filename
            if not filepath.exists():
                print(f"  WARNING: Missing file: {filepath}")
                continue

            arcname = f"{ADDON_DIR}/{filename}"
            zf.write(filepath, arcname)
            print(f"  Added: {arcname}")

    size_kb = output_path.stat().st_size / 1024
    print(f"\nBuild complete: {output_path} ({size_kb:.1f} KB)")
    print(f"\nInstall in Blender:")
    print(f"  Blender 4.2+: Edit > Preferences > Get Extensions > Install from Disk")
    print(f"  Blender 3.x:  Edit > Preferences > Add-ons > Install")


def main():
    parser = argparse.ArgumentParser(
        description="Build EditPoly Modifier addon ZIP for distribution"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Output ZIP file path (default: editpoly_modifier_vX.Y.Z.zip)",
    )
    parser.add_argument(
        "--version", "-v",
        type=str,
        default=None,
        help="Set version before building (format: X.Y.Z)",
    )

    args = parser.parse_args()

    # Determine addon directory (same directory as this script)
    script_dir = Path(__file__).parent.resolve()
    addon_dir = script_dir / ADDON_DIR

    if not addon_dir.exists():
        print(f"Error: Addon directory not found: {addon_dir}")
        sys.exit(1)

    # Update version if specified
    if args.version:
        update_version(addon_dir, args.version)
        version = args.version
    else:
        # Read current version from manifest
        manifest = (addon_dir / "blender_manifest.toml").read_text()
        match = re.search(r'version\s*=\s*"([\d.]+)"', manifest)
        version = match.group(1) if match else "1.0.0"

    # Determine output path
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = script_dir / f"editpoly_modifier_v{version}.zip"

    build_zip(addon_dir, output_path)


if __name__ == "__main__":
    main()
