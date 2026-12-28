"""Frontend code generation options for the plugin creator."""

import questionary
from questionary.prompts.common import Choice

from .helpers import info, remove_dir, remove_file

# Version requirements for core frontend libraries
MIN_REACT_VERSION = "19.2.4"
MIN_MANTINE_VERSION = "9.2.1"
MIN_LINGUI_VERSION = "5.9.2"
MIN_VITE_VERSION = "6.4.2"


def frontend_features() -> dict:
    """Provide a list of frontend features to enable."""

    return {
        "dashboard": "Custom dashboard items",
        "panel": "Custom panel items",
        "settings": "Custom settings display",
        "spotlight": "Custom spotlight actions",
        "route": "Custom pages (routes)",
        "navigation": "Custom navigation tabs",
        "primary_action": "Custom primary actions (page header buttons)",
        "table_action": "Custom table actions (InvenTree 1.8+)",
        "file_viewer": "Custom file viewers (InvenTree 1.8+)",
    }


def feature_files() -> dict:
    """Map each frontend feature to its source file.

    Features which are defined entirely in Python code are not listed here.
    """

    return {
        "dashboard": "Dashboard.tsx",
        "panel": "Panel.tsx",
        "settings": "Settings.tsx",
        "spotlight": "Spotlight.tsx",
        "route": "Route.tsx",
        "primary_action": "PrimaryAction.tsx",
        "table_action": "TableAction.tsx",
        "file_viewer": "FileViewer.tsx",
    }


def default_features() -> list:
    """Return the features which are pre-selected when prompting the user."""

    return ["dashboard", "panel", "settings", "spotlight"]


def requires_frontend(features: dict) -> bool:
    """Return True if any of the selected features require frontend source files."""

    return any(features.get(key, False) for key in feature_files())


def all_features() -> dict:
    """Select all features by default."""
    return {key: True for key in frontend_features()}


def no_features() -> dict:
    """Select no features by default."""
    return {key: False for key in frontend_features()}


def enable_translation() -> bool:
    """Ask the user if they want to enable translation support."""
    return questionary.confirm(
        "Enable translation support?",
        default=True,
    ).ask()


def select_features() -> dict:
    """Select which frontend features to enable."""

    choices = [
        Choice(
            title=title,
            checked=key in default_features(),
        )
        for key, title in frontend_features().items()
    ]

    selected = questionary.checkbox(
        "Select frontend features to enable", choices=choices
    ).ask()

    selected_keys = [
        key for key, value in frontend_features().items() if value in selected
    ]

    return {key: key in selected_keys for key in frontend_features()}


def remove_frontend(plugin_dir: str) -> None:
    """If frontend code is not required, remove it!"""
    remove_dir(plugin_dir, "frontend")

    # The translation check requires the frontend code
    remove_file(plugin_dir, ".github", "workflows", "translations.yaml")


def define_frontend(enabled: bool, defaults: bool = False) -> dict:
    """Define the frontend code options for the plugin."""

    frontend = {
        "react_version": MIN_REACT_VERSION,
        "mantine_version": MIN_MANTINE_VERSION,
        "lingui_version": MIN_LINGUI_VERSION,
        "vite_version": MIN_VITE_VERSION,
    }

    if enabled:
        features = all_features() if defaults else select_features()

        # Do not generate frontend code if there is nothing to build
        has_source = requires_frontend(features)

        frontend.update({
            "enabled": has_source,
            "features": features,
            "translation": has_source and (defaults or enable_translation()),
        })
    else:
        frontend.update({
            "enabled": False,
            "translation": False,
            "features": no_features(),
        })

    return frontend


def update_frontend(plugin_dir: str, context: dict) -> None:
    """Update the frontend code for the plugin."""

    info("Cleaning up frontend files...")

    features = context["frontend"]["features"] or []
    translation = context["frontend"].get("translation", False)

    # Remove features which are not needed
    for feature, filename in feature_files().items():
        if not features.get(feature, False):
            info(f"- Removing unused frontend feature: {feature}")

            remove_file(plugin_dir, "frontend", "src", filename)

    if not translation:
        # Remove translation files and configuration from the frontend code
        remove_dir(plugin_dir, "frontend", "src", "locales")
        remove_file(plugin_dir, "frontend", "src", "locales.tsx")
        remove_file(plugin_dir, "frontend", "lingui.config.ts")

        # Remove the translation check from the CI configuration
        remove_file(plugin_dir, ".github", "workflows", "translations.yaml")
