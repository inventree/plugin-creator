"""InvenTree plugin mixin selection."""

import os

import questionary
from questionary.prompts.common import Choice

from .helpers import info, remove_dir, remove_file


def available_mixins() -> dict:
    """Return the available plugin mixin classes, with a brief description of each."""
    # TODO: Support the commented out mixins

    return {
        # 'ActionMixin',
        # Note: 'APICallMixin' must be listed before 'SettingsMixin'
        'APICallMixin': 'Call external APIs (InvenTree 1.8+)',
        'AppMixin': 'Add custom database models',
        # 'BarcodeMixin',
        'CurrencyExchangeMixin': 'Provide currency exchange rates',
        'EventMixin': 'Respond to InvenTree events',
        # 'DataExportMixin',
        # 'IconPackMixin',
        # 'LabelPrintingMixin',
        'LocateMixin': 'Locate stock items and locations',
        # 'MailMixin',
        # 'NavigationMixin',
        # 'NotificationMixin',
        'ReportMixin': 'Add custom data to reports and labels',
        'ScheduleMixin': 'Run scheduled background tasks',
        'SettingsMixin': 'Add configurable plugin settings',
        # 'SupplierBarcodeMixin',
        'TransitionMixin': 'Customize order status transitions',
        'UrlsMixin': 'Add custom API endpoints',
        'UserInterfaceMixin': 'Add custom user interface elements',
        'ValidationMixin': 'Add custom data validation rules',
    }


def get_mixins() -> list:
    """Ask user to select plugin mixins."""
    # Default mixins to select
    defaults = ['SettingsMixin', 'UserInterfaceMixin']

    choices = [
        Choice(
            title=f'{name} - {description}', value=name, checked=name in defaults
        )
        for name, description in available_mixins().items()
    ]

    return questionary.checkbox('Select plugin mixins', choices=choices).ask()


def cleanup_mixins(plugin_dir: str, context: dict) -> list:
    """Post-build step to remove certain files based on selected mixins."""
    info('Cleaning up Python files...')

    mixins = context['plugin_mixins']['mixin_list']

    src_dir = os.path.join(plugin_dir, context['package_name'])

    if 'AppMixin' not in mixins:
        # Remove files associated with the AppMixin
        remove_dir(src_dir, 'migrations')
        remove_file(src_dir, 'apps.py')
        remove_file(src_dir, 'admin.py')
        remove_file(src_dir, 'models.py')

    if 'UrlsMixin' not in mixins:
        # Remove files associated with the UrlsMixin
        remove_file(src_dir, 'serializers.py')
        remove_file(src_dir, 'views.py')
