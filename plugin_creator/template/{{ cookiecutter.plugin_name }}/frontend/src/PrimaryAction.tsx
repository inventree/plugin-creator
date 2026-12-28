import { notifications } from '@mantine/notifications';

// Import for type checking
import type { InvenTreePluginContext } from '@inventreedb/ui';

/**
 * Custom primary action, which is called when the button in the page header is clicked.
 *
 * - inventreeContext: The InvenTree plugin context
 * - serverContext: The 'context' data provided by the 'get_ui_primary_actions' method in the plugin code
 *
 * Refer to the InvenTree documentation for further information:
 * https://docs.inventree.org/en/latest/plugins/mixins/ui/#primary-actions
 */
export function {{ cookiecutter.plugin_name }}PrimaryAction({
    inventreeContext,
    serverContext
}: {
    inventreeContext: InvenTreePluginContext;
    serverContext: Record<string, any>;
}) {

    // Simply display a notification when the button is clicked
    // Replace this with any custom action
    notifications.show({
        title: '{{ cookiecutter.plugin_title }}',
        message: `Hello ${inventreeContext.user?.username?.()}, you are viewing part ${serverContext?.part_id}`,
        color: 'green',
    });
}
