"""InvenTree plugin mixin selection."""

import os

import questionary
from questionary.prompts.common import Choice

from .helpers import info, remove_dir, remove_file


def available_mixins() -> dict:
    """Return the available plugin mixin classes, with a brief description of each."""
    # TODO: Support the commented out mixins

    return {
        # 'ActionMixin': 'Run custom actions via the API',
        # 'AllocateMixin': 'Customize automatic stock allocation',
        "APICallMixin": "Call external APIs (InvenTree 1.8+)",
        "AppMixin": "Add custom database models",
        # 'BarcodeMixin': 'Support custom barcode formats',
        "CurrencyExchangeMixin": "Provide currency exchange rates",
        # 'DataExportMixin': 'Customize data exports',
        "EventMixin": "Respond to InvenTree events",
        # 'IconPackMixin': 'Add custom icon packs',
        # 'LabelPrintingMixin': 'Support custom label printers',
        "LocateMixin": "Locate stock items and locations",
        # 'MachineDriverMixin': 'Add custom machine types and drivers',
        # 'MailMixin': 'Process incoming and outgoing emails',
        # 'NotificationMixin': 'Send notifications via external services',
        "ReportMixin": "Add custom data to reports and labels",
        "ScheduleMixin": "Run scheduled background tasks",
        "SettingsMixin": "Add configurable plugin settings",
        "SupplierBarcodeMixin": "Decode supplier barcodes",
        "SupplierDataMixin": "Fetch live supplier part data (InvenTree 1.9+)",
        "SupplierMixin": "Import part data from suppliers (InvenTree 1.1+)",
        "TransitionMixin": "Customize order status transitions",
        "UrlsMixin": "Add custom API endpoints",
        "UserInterfaceMixin": "Add custom user interface elements",
        "ValidationMixin": "Add custom data validation rules",
        # 'WellKnownMixin': 'Advertise well-known URLs',
    }


def required_mixins() -> dict:
    """Return the mixins which must also be selected, when a given mixin is selected."""
    return {
        # The supplier company is selected via a plugin setting
        "SupplierBarcodeMixin": ["SettingsMixin"],
        "SupplierDataMixin": ["SettingsMixin"],
        # SupplierMixin extends SettingsMixin - list it, so that SETTINGS is generated
        "SupplierMixin": ["SettingsMixin"],
    }


def add_required_mixins(mixins: list) -> list:
    """Add any mixins which are required by the selected mixins."""
    mixins = list(mixins)

    for mixin, required in required_mixins().items():
        if mixin not in mixins:
            continue

        for req in required:
            if req not in mixins:
                info(f"- Adding {req} (required by {mixin})")
                mixins.append(req)

    return mixins


def mixin_min_versions() -> dict:
    """Return the minimum InvenTree version required by each mixin (if any)."""
    return {
        "APICallMixin": "1.8.0",
        "SupplierMixin": "1.1.0",
        "SupplierDataMixin": "1.9.0",
    }


def min_version(mixins: list) -> str:
    """Return the minimum InvenTree version required by the selected mixins.

    Returns:
        A version string (e.g. '1.8.0'), or an empty string if there is no requirement.
    """
    versions = [
        version for mixin, version in mixin_min_versions().items() if mixin in mixins
    ]

    if not versions:
        return ""

    return max(versions, key=lambda v: tuple(int(x) for x in v.split(".")))


def order_mixins(mixins: list) -> list:
    """Sort mixins into the order in which the plugin class must inherit from them.

    Some mixins extend (or rely on) another mixin, and must be listed before it:

    - SupplierBarcodeMixin extends BarcodeMixin
    - SupplierMixin extends SettingsMixin
    - APICallMixin must be listed before SettingsMixin

    So, these "base" mixins are moved to the end. The order is otherwise unchanged.
    """
    base_mixins = ["BarcodeMixin", "SettingsMixin"]

    return sorted(mixins, key=lambda mixin: mixin in base_mixins)


def get_mixins() -> list:
    """Ask user to select plugin mixins."""
    # Default mixins to select
    defaults = ["SettingsMixin", "UserInterfaceMixin"]

    choices = [
        Choice(title=f"{name} - {description}", value=name, checked=name in defaults)
        for name, description in available_mixins().items()
    ]

    return questionary.checkbox("Select plugin mixins", choices=choices).ask()


def cleanup_mixins(plugin_dir: str, context: dict) -> list:
    """Post-build step to remove certain files based on selected mixins."""
    info("Cleaning up Python files...")

    mixins = context["plugin_mixins"]["mixin_list"]

    src_dir = os.path.join(plugin_dir, context["package_name"])

    if "AppMixin" not in mixins:
        # Remove files associated with the AppMixin
        remove_dir(src_dir, "migrations")
        remove_file(src_dir, "apps.py")
        remove_file(src_dir, "admin.py")
        remove_file(src_dir, "models.py")

    if "UrlsMixin" not in mixins:
        # Remove files associated with the UrlsMixin
        remove_file(src_dir, "serializers.py")
        remove_file(src_dir, "views.py")
