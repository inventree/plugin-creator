"""{{ cookiecutter.plugin_description }}"""

{% if "TransitionMixin" in cookiecutter.plugin_mixins.mixin_list -%}
from collections.abc import Callable
from django.db.models import Model
from django.core.exceptions import ValidationError
from generic.states import TransitionMethod
from order.models import PurchaseOrder
from order.status_codes import PurchaseOrderStatus
{% endif %}
from plugin import InvenTreePlugin
{% if cookiecutter.plugin_mixins.mixin_list %}
from plugin.mixins import {{ cookiecutter.plugin_mixins.mixin_list | map('trim') | join(', ') }}
{%- if "APICallMixin" in cookiecutter.plugin_mixins.mixin_list %}
from plugin.mixins import api
{%- endif %}
{% endif %}
from . import PLUGIN_VERSION

{% if cookiecutter.plugin_mixins.mixin_list %}
class {{ cookiecutter.plugin_name }}({{ cookiecutter.plugin_mixins.mixin_list | map('trim') | join(', ') }}, InvenTreePlugin):
{% else %}
class {{ cookiecutter.plugin_name }}(InvenTreePlugin):
    {% endif %}
    """{{ cookiecutter.plugin_name }} - custom InvenTree plugin."""

    # Plugin metadata
    TITLE = "{{ cookiecutter.plugin_title }}"
    NAME = "{{ cookiecutter.plugin_name }}"
    SLUG = "{{ cookiecutter.plugin_slug }}"
    DESCRIPTION = "{{ cookiecutter.plugin_description }}"
    VERSION = PLUGIN_VERSION

    # Additional project information
    AUTHOR = "{{ cookiecutter.author_name }}"
    {% if cookiecutter.project_url -%}
    WEBSITE = "{{ cookiecutter.project_url }}"
    {%- endif %}
    LICENSE = "{{ cookiecutter.license_key }}"

    # Optionally specify supported InvenTree versions
    {%- if "APICallMixin" in cookiecutter.plugin_mixins.mixin_list %}
    MIN_VERSION = '1.8.0'  # Required for the APICallMixin features used by this plugin
    {%- else %}
    # MIN_VERSION = '0.18.0'
    {%- endif %}
    # MAX_VERSION = '2.0.0'

    {% if "UserInterfaceMixin" in cookiecutter.plugin_mixins.mixin_list -%}
    {%- if cookiecutter.frontend.features.settings -%}
    # Render custom UI elements to the plugin settings page
    ADMIN_SOURCE = "Settings.js:RenderPluginSettings"
    {%- endif -%}
    {%- endif -%}

    {%- if cookiecutter.plugin_mixins.mixin_list %}
    {% if "ScheduleMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Scheduled tasks (from ScheduleMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/schedule/
    SCHEDULED_TASKS = {
        # Define your scheduled tasks here...
    }
    {%- endif %}
    {% if "SettingsMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Plugin settings (from SettingsMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/settings/
    SETTINGS = {
        # Define your plugin settings here...
        'CUSTOM_VALUE': {
            'name': 'Custom Value',
            'description': 'A custom value',
            'validator': int,
            'default': 42,
        },
        {%- if "APICallMixin" in cookiecutter.plugin_mixins.mixin_list %}
        'API_URL': {
            'name': 'API URL',
            'description': 'Host name of the external API (without the https:// prefix)',
            'default': 'api.example.com',
        },
        'API_KEY': {
            'name': 'API Key',
            'description': 'Key used to authenticate with the external API',
            'protected': True,  # Hide the value from users
        },
        {%- endif %}
    }
    {%- endif %}
    {% if "APICallMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Call an external API (from APICallMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/api/
    {%- if "SettingsMixin" in cookiecutter.plugin_mixins.mixin_list %}
    API_URL_SETTING = 'API_URL'

    # Send the API key as a bearer token - other authentication strategies are available
    API_AUTH = api.TokenAuth(api.Setting('API_KEY'))
    {%- else %}
    # Tip: Use the SettingsMixin to store the URL and credentials as plugin settings
    API_AUTH = api.NoAuth()

    def get_api_url(self):
        """Return the base URL of the external API."""
        return 'https://api.example.com'
    {%- endif %}

    def fetch_example_data(self, item_id):
        """Fetch data from the external API.

        Each call is recorded, and can be viewed by administrators.

        Returns:
            The decoded JSON response, or None if the call failed.
        """
        try:
            # Values provided via 'url_args' are encoded: do not insert untrusted values into the endpoint
            return self.api_call(
                'items',
                url_args={'id': item_id},
                key='items',  # Label used to identify this call in the logs
                raise_for_status=True,
            )
        except api.ApiCallError:
            # More specific exceptions are also available, e.g. api.ApiNotFoundError
            return None
    {%- endif %}
    {% if "CurrencyExchangeMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Support for currency exchange rates (from CurrencyExchangeMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/currency/
    def update_exchange_rates(self, base_currency: str, symbols: list[str]) -> dict:
        """Update currency exchange rates for InvenTree."""
        # Example implementation
        return {
            'USD': 1.0,
            'EUR': 0.85,
            'GBP': 0.75,
        }
    {%- endif %}
    {% if "EventMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Respond to InvenTree events (from EventMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/event/
    def wants_process_event(self, event: str) -> bool:
        """Return True if the plugin wants to process the given event."""
        # Example: only process the 'create part' event
        return event == 'part_part.created'
    
    def process_event(self, event: str, *args, **kwargs) -> None:
        """Process the provided event."""
        print("Processing custom event:", event)
        print("Arguments:", args)
        print("Keyword arguments:", kwargs)
    {%- endif %}
    {% if "LocateMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Perform custom locate operations (from LocateMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/locate/
    def locate_stock_item(self, item_id: int):
        """Attempt to locate a particular StockItem."""
        ...

    def locate_stock_location(self, location_id: int):
        """Attempt to locate a particular StockLocation."""
        ...
    {%- endif %}
    {% if "ReportMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Custom report context (from ReportMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/report/
    def add_label_context(self, label_instance, model_instance, request, context, **kwargs):
        """Add custom context data to a label rendering context."""
        
        # Add custom context data to the label rendering context
        context['foo'] = 'label_bar'

    def add_report_context(self, report_instance, model_instance, request, context, **kwargs):
        """Add custom context data to a report rendering context."""
        
        # Add custom context data to the report rendering context
        context['foo'] = 'report_bar'

    def report_callback(self, template, instance, report, request, **kwargs):
        """Callback function called after a report is generated."""
        ...

    {%- endif %}
    {% if "UrlsMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Custom URL endpoints (from UrlsMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/urls/
    def setup_urls(self):
        """Configure custom URL endpoints for this plugin."""
        from django.urls import path

        from .views import ExampleView

        return [
            # Provide path to a simple custom view - replace this with your own views
            path('example/', ExampleView.as_view(), name='example-view'),
        ]

    {%- endif %}
    {% if "UserInterfaceMixin" in cookiecutter.plugin_mixins.mixin_list %}

    # User interface elements (from UserInterfaceMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/ui/
    {% if cookiecutter.frontend.features.panel %}
    # Custom UI panels
    def get_ui_panels(self, request, context: dict, **kwargs):
        """Return a list of custom panels to be rendered in the InvenTree user interface."""

        panels = []

        # Only display this panel for the 'part' target
        if context.get('target_model') == 'part':
            panels.append({
                'key': '{{ cookiecutter.plugin_slug }}-panel',
                'title': '{{ cookiecutter.plugin_title }}',
                'description': 'Custom panel description',
                'icon': 'ti:mood-smile:outline',
                'source': self.plugin_static_file('Panel.js:Render{{ cookiecutter.plugin_name }}Panel'),
                'context': {
                    # Provide additional context data to the panel
                    {%- if "SettingsMixin" in cookiecutter.plugin_mixins.mixin_list %}
                    'settings': self.get_settings_dict(),
                    {% endif -%}
                    'foo': 'bar'
                }
            })
        
        return panels
    {% endif %}

    {% if cookiecutter.frontend.features.dashboard -%}
    # Custom dashboard items
    def get_ui_dashboard_items(self, request, context: dict, **kwargs):
        """Return a list of custom dashboard items to be rendered in the InvenTree user interface."""

        # Example: only display for 'staff' users
        if not request.user or not request.user.is_staff:
            return []
        
        items = []

        items.append({
            'key': '{{ cookiecutter.plugin_slug }}-dashboard',
            'title': '{{ cookiecutter.plugin_title }} Dashboard Item',
            'description': 'Custom dashboard item',
            'icon': 'ti:dashboard:outline',
            'source': self.plugin_static_file('Dashboard.js:Render{{ cookiecutter.plugin_name }}DashboardItem'),
            'context': {
                # Provide additional context data to the dashboard item
                {%- if "SettingsMixin" in cookiecutter.plugin_mixins.mixin_list %}
                'settings': self.get_settings_dict(),
                {% endif -%}
                'bar': 'foo'
            }
        })

        return items
    {% endif %}

    {% if cookiecutter.frontend.features.spotlight -%}
    def get_ui_spotlight_actions(self, request, context, **kwargs):
        """Return a list of custom spotlight actions to be made available."""
        return [
            {
                'key': 'sample-spotlight-action',
                'title': 'Hello Action',
                'description': 'Hello from {{ cookiecutter.plugin_name }}',
                'icon': 'ti:heart-handshake:outline',
                'source': self.plugin_static_file(
                    'Spotlight.js:{{ cookiecutter.plugin_name }}SpotlightAction'
                ),
            }
        ]
    {% endif %}

    {% if cookiecutter.frontend.features.route -%}
    # Custom pages
    def get_ui_routes(self, request, context, **kwargs):
        """Return a list of custom pages to be made available in the InvenTree user interface."""
        return [
            {
                'key': '{{ cookiecutter.plugin_slug }}-page',
                'title': '{{ cookiecutter.plugin_title }} Page',
                'description': 'Custom page',
                'source': self.plugin_static_file('Route.js:Render{{ cookiecutter.plugin_name }}Page'),
                'options': {
                    # The page is available at /web/plugin/{{ cookiecutter.plugin_slug }}/page
                    'path': 'page',
                },
            }
        ]
    {% endif %}

    {% if cookiecutter.frontend.features.navigation -%}
    # Custom navigation tabs
    def get_ui_navigation_items(self, request, context, **kwargs):
        """Return a list of custom tabs to be displayed in the main navigation bar."""
        return [
            {
                'key': '{{ cookiecutter.plugin_slug }}-navigation',
                'title': '{{ cookiecutter.plugin_title }}',
                'options': {
                    # Path is relative to the base URL of the web interface (no leading slash)
                    {%- if cookiecutter.frontend.features.route %}
                    'url': 'plugin/{{ cookiecutter.plugin_slug }}/page',
                    {%- else %}
                    # Replace this with the page you wish to link to
                    'url': 'home',
                    {%- endif %}
                },
            }
        ]
    {% endif %}

    {% if cookiecutter.frontend.features.primary_action -%}
    # Custom primary actions
    def get_ui_primary_actions(self, request, context, **kwargs):
        """Return a list of custom action buttons to be displayed in the page header."""

        # Only display this action when viewing a particular part
        if context.get('target_model') != 'part' or not context.get('target_id'):
            return []

        return [
            {
                'key': '{{ cookiecutter.plugin_slug }}-primary-action',
                'title': '{{ cookiecutter.plugin_title }} Action',
                'description': 'Custom primary action',
                'icon': 'ti:bolt:outline',
                # This function is called when the button is clicked
                # To link to another page instead, provide a 'url' value in the 'options'
                'source': self.plugin_static_file('PrimaryAction.js:{{ cookiecutter.plugin_name }}PrimaryAction'),
                'options': {
                    'color': 'blue',
                },
                'context': {
                    # Provide additional context data to the action
                    'part_id': context.get('target_id'),
                },
            }
        ]
    {% endif %}

    {% if cookiecutter.frontend.features.table_action -%}
    # Custom table actions
    # Note: Requires InvenTree 1.8 or newer (ignored by older versions)
    def get_ui_table_actions(self, request, context, **kwargs):
        """Return a list of custom actions to be displayed in the header of a table."""

        # Only display this action for tables which contain parts
        if context.get('model_type') != 'part':
            return []

        return [
            {
                'key': '{{ cookiecutter.plugin_slug }}-table-action',
                'title': '{{ cookiecutter.plugin_title }} Table Action',
                'description': 'Custom table action',
                'icon': 'ti:list-check:outline',
                # This function is called when the button is clicked
                'source': self.plugin_static_file('TableAction.js:{{ cookiecutter.plugin_name }}TableAction'),
                'options': {
                    'color': 'blue',
                    # Disable the button until at least one row is selected
                    'requires_selection': True,
                },
            }
        ]
    {% endif %}

    {% if cookiecutter.frontend.features.file_viewer -%}
    # Custom file viewers
    # Note: Requires InvenTree 1.8 or newer (ignored by older versions)
    def get_ui_file_viewers(self, request, context, **kwargs):
        """Return a list of custom viewers for file attachments."""
        return [
            {
                'key': '{{ cookiecutter.plugin_slug }}-file-viewer',
                'title': '{{ cookiecutter.plugin_title }} Viewer',
                'description': 'Custom file viewer',
                'icon': 'ti:file-text:outline',
                'source': self.plugin_static_file('FileViewer.js:Render{{ cookiecutter.plugin_name }}FileViewer'),
                'options': {
                    # Specify the file types which are supported by this viewer
                    # By default, plugin viewers are shown ahead of any built-in viewers
                    'extensions': ['log'],
                    # Maximum supported file size (in bytes)
                    'max_size': 1024 * 1024,
                },
            }
        ]
    {%- endif -%}
    {%- endif -%}
    {%- endif %}
    {%- if "ValidationMixin" in cookiecutter.plugin_mixins.mixin_list %}

    # Custom data validation (from ValidationMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/validation/
    def validate_model_deletion(self, instance, **kwargs):
        """Run custom validation when a model instance is being deleted."""
        ...

    def validate_model_instance(self, instance, deltas=None, **kwargs):
        """Run custom validation on a database model instance."""
        ...
    
    def validate_part_name(self, name, part, **kwargs):
        """Perform validation on a proposed Part name."""
        ...

    def validate_part_ipn(self, ipn, part, **kwargs):
        """Perform validation on a proposed Part IPN."""
        ...

    def validate_part_parameter(self, parameter, data, **kwargs):
        """Perform validation on a proposed Part parameter."""
        ...

    def validate_batch_code(self, batch_code, stock_item, **kwargs):
        """Perform validation on a proposed StockItem batch code."""
        ...

    def generate_batch_code(self, **kwargs):
        """Generate a new StockItem batch code."""
        ...

    def validate_serial_number(self, serial, part, stock_item, **kwargs):
        """Perform validation on a proposed StockItem serial number."""
        ...

    def convert_serial_to_int(self, serial, **kwargs) -> int:
        """Convert a serial number to an integer value."""
        ...
        
    def get_latest_serial_number(self, part, **kwargs):
        """Return the latest serial number for a given part."""
        ...

    def increment_serial_number(self, serial, part=None, **kwargs):
        """Increment a serial number."""
        ...
    {%- endif %}
    {% if "TransitionMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Custom transition logic (from TransitionMixin)
    class CustomTransitionHandler(TransitionMethod):
        """Example transition handler."""

        def transition(
            self,
            current_state: int,
            target_state: int,
            instance: Model,
            default_action: Callable,
            **kwargs
        ) -> bool:
            """Apply custom logic to a state transition.

            Prevent cancelling of a PurchaseOrder.
            """
            if isinstance(instance, PurchaseOrder) and target_state == PurchaseOrderStatus.CANCELLED.value:
                # Prevent cancellation of purchase orders
                raise ValidationError("Cancelling purchase orders is not allowed by this plugin!")
            
            # Return False to indicate that the custom logic did not apply, and that the default action should be attempted
            return False

    TRANSITION_HANDLERS = [CustomTransitionHandler()]
    {%- endif %}
