import { Button, Group, Stack, Text, Title } from '@mantine/core';

// Import for type checking
import { checkPluginVersion, type InvenTreePluginContext } from '@inventreedb/ui';

/**
 * Render a custom page with the provided context.
 * The URL of the page is defined by the 'get_ui_routes' method in the plugin code.
 *
 * Refer to the InvenTree documentation for further information:
 * https://docs.inventree.org/en/latest/plugins/mixins/ui/#routes
 */
function PluginPage({
    context
}: {
    context: InvenTreePluginContext;
}) {

    return (
        <Stack gap='md' p='md'>
            <Title order={3}>{{ cookiecutter.plugin_title }} Page</Title>
            <Text>This is a custom page, provided by the {{ cookiecutter.plugin_name }} plugin.</Text>
            <Text>Username: {context.user?.username?.()}</Text>
            <Group>
                <Button onClick={() => context.navigate('/home')}>
                    Go to Dashboard
                </Button>
            </Group>
        </Stack>
    );
}


// This is the function which is called by InvenTree to render the actual page
export function Render{{ cookiecutter.plugin_name }}Page(context: InvenTreePluginContext) {
    checkPluginVersion(context);
    return <PluginPage context={context} />;
}
