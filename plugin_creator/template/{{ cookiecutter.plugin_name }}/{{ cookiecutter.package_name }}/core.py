"""{{ cookiecutter.plugin_description }}"""

{% if "SupplierBarcodeMixin" in cookiecutter.plugin_mixins.mixin_list and "SupplierMixin" in cookiecutter.plugin_mixins.mixin_list -%}
from company.models import Company, ManufacturerPart, SupplierPart
from part.models import Part
{% elif "SupplierMixin" in cookiecutter.plugin_mixins.mixin_list -%}
from company.models import ManufacturerPart, SupplierPart
from part.models import Part
{% elif "SupplierBarcodeMixin" in cookiecutter.plugin_mixins.mixin_list -%}
from company.models import Company
{% endif %}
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
{%- if "SupplierMixin" in cookiecutter.plugin_mixins.mixin_list %}
from plugin.mixins import supplier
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
    {%- if cookiecutter.min_version %}
    MIN_VERSION = '{{ cookiecutter.min_version }}'  # Required for the mixins used by this plugin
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
        {%- if "SupplierBarcodeMixin" in cookiecutter.plugin_mixins.mixin_list or "SupplierDataMixin" in cookiecutter.plugin_mixins.mixin_list or "SupplierMixin" in cookiecutter.plugin_mixins.mixin_list %}
        # The supplier company which this plugin integrates with
        'SUPPLIER': {
            'name': 'Supplier',
            'description': 'The supplier company which this plugin integrates with',
            'model': 'company.company',
            'model_filters': {'is_supplier': True},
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
    {% if "SupplierBarcodeMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Decode supplier barcodes (from SupplierBarcodeMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/barcode/#supplierbarcodemixin
    # The mixin matches the decoded fields against parts and purchase orders,
    # for the supplier company returned by get_supplier()
    def get_supplier(self, cache: bool = False):
        """Return the supplier company selected in the 'SUPPLIER' setting.

        Replaces the SupplierBarcodeMixin default, which reads a separate 'SUPPLIER_ID' setting.
        """
        if cache and hasattr(self, '_supplier'):
            return self._supplier

        supplier = None

        if pk := self.get_setting('SUPPLIER'):
            supplier = Company.objects.filter(pk=pk, is_supplier=True).first()

        if cache:
            self._supplier = supplier

        return supplier

    def extract_barcode_fields(self, barcode_data: str) -> dict[str, str]:
        """Extract the data fields from a supplier barcode.

        This is called for every scanned barcode: return an empty dict
        (rather than raising an exception) if the barcode is not from this supplier.

        Barcode data is untrusted user input: check its format strictly
        (e.g. with re.fullmatch) before decoding it.

        Returns:
            A dict which maps standard field names (e.g. self.SUPPLIER_PART_NUMBER) to values
        """
        # TODO: Decode barcodes in this supplier's format
        # Tip: self.parse_ecia_barcode2d(barcode_data) decodes ECIA standard barcodes
        return {}
    {%- endif %}
    {% if "SupplierDataMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Fetch live data for existing supplier parts (from SupplierDataMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/supplier_data/
    def supports_supplier_part(self, supplier_part) -> bool:
        """Return True if this plugin can provide data for the given supplier part."""
        # Support supplier parts from the company selected in the 'SUPPLIER' setting
        pk = self.get_setting('SUPPLIER', cache=True)

        return bool(pk) and str(supplier_part.supplier_id) == str(pk)

    def fetch_supplier_data(self, supplier_part, **kwargs):
        """Look up one supplier part at the supplier.

        The returned data is checked, then written to the supplier part, by the mixin.

        Returns:
            A supplier_data.SupplierPartData object, or None if the supplier does not know the part
        """
        # TODO: Request data for supplier_part.SKU from the supplier, and return it, e.g.
        # from decimal import Decimal
        # from plugin.mixins import supplier_data
        #
        # return supplier_data.SupplierPartData(
        #     sku=supplier_part.SKU,
        #     available=Decimal(100),
        #     lead_time_days=14,
        #     price_breaks=[
        #         supplier_data.PriceBreak(quantity=1, price=Decimal('1.50'), currency='USD'),
        #     ],
        # )
    {%- endif %}
    {% if "SupplierMixin" in cookiecutter.plugin_mixins.mixin_list %}
    # Import parts from a supplier (from SupplierMixin)
    # Ref: https://docs.inventree.org/en/latest/plugins/mixins/supplier/
    # The mixin adds a 'SUPPLIER' setting, which selects the supplier company
    def get_suppliers(self) -> list[supplier.Supplier]:
        """Return the suppliers which this plugin connects to."""
        # TODO: Return one Supplier for each supplier (or set of credentials), e.g.
        # return [supplier.Supplier(slug='my-supplier', name='My Supplier')]
        return []

    def get_search_results(self, supplier_slug: str, term: str) -> list[supplier.SearchResult]:
        """Search the supplier for parts matching the given term."""
        # TODO: Search the supplier, and return a SearchResult for each matching part
        return []

    def get_import_data(self, supplier_slug: str, part_id: str):
        """Return the supplier's data for the selected part.

        The returned object is passed to the other import methods.

        Raises:
            supplier.PartNotFoundError: If the part cannot be found
        """
        # TODO: Fetch the part data from the supplier
        raise supplier.PartNotFoundError()

    def get_pricing_data(self, data) -> dict[int, tuple[float, str]]:
        """Return the price breaks for the part, e.g. {1: (1.50, 'USD'), 100: (1.20, 'USD')}."""
        # TODO: Extract the price breaks from the part data
        return {}

    def get_parameters(self, data) -> list[supplier.ImportParameter]:
        """Return the parameters for the part."""
        # TODO: Extract the parameters from the part data
        return []

    def import_part(self, data, *, category, creation_user) -> Part:
        """Create (or find) the Part for the imported data.

        Arguments:
            data: The object returned by get_import_data
            category: The PartCategory selected by the user (may be None)
            creation_user: The User who is importing the part (may be None)
        """
        # TODO: Create the part, e.g. Part.objects.create(name=..., category=category, purchaseable=True)
        raise NotImplementedError('import_part is not implemented')

    def import_manufacturer_part(self, data, *, part: Part) -> ManufacturerPart:
        """Create (or find) the ManufacturerPart for the imported data."""
        # TODO: Find or create the manufacturer company, and create the manufacturer part
        raise NotImplementedError('import_manufacturer_part is not implemented')

    def import_supplier_part(
        self, data, *, part: Part, manufacturer_part: ManufacturerPart
    ) -> SupplierPart:
        """Create (or find) the SupplierPart for the imported data."""
        # TODO: Create the supplier part, for the company returned by self.supplier_company
        raise NotImplementedError('import_supplier_part is not implemented')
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
