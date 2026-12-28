import { notifications } from '@mantine/notifications';

// Import for type checking
import type { InvenTreePluginContext } from '@inventreedb/ui';

/**
 * Custom table action, which is called when the button in the table header is clicked.
 *
 * - featureContext: Information about the table, including the selected rows
 * - inventreeContext: The InvenTree plugin context
 *
 * Any API endpoint which is called from here must check the permissions of the user.
 *
 * Refer to the InvenTree documentation for further information:
 * https://docs.inventree.org/en/latest/plugins/mixins/ui/#table-actions
 */
export function {{ cookiecutter.plugin_name }}TableAction({
    featureContext,
    inventreeContext
}: {
    featureContext: {
        selectedIds: (number | string)[];
        refreshTable: () => void;
        clearSelectedRecords: () => void;
    };
    inventreeContext: InvenTreePluginContext;
}) {
    const { selectedIds, clearSelectedRecords } = featureContext;

    // Simply display the selected items when the button is clicked
    // Replace this with any custom action
    notifications.show({
        title: '{{ cookiecutter.plugin_title }}',
        message: `Hello ${inventreeContext.user?.username?.()}, you selected parts: ${selectedIds.join(', ')}`,
        color: 'green',
    });

    clearSelectedRecords();
}
