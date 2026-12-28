/**
 * Custom file viewer, which is called when a matching file attachment is opened.
 *
 * - ref: The HTML element into which the file should be rendered
 * - file: Information about the file
 * - getBlob: Function to download the file contents
 *
 * Refer to the InvenTree documentation for further information:
 * https://docs.inventree.org/en/latest/plugins/mixins/ui/#file-viewers
 */
export async function Render{{ cookiecutter.plugin_name }}FileViewer({
    featureContext
}: {
    featureContext: {
        ref: HTMLDivElement;
        file: { filename: string; extension: string; size?: number };
        getBlob: () => Promise<Blob>;
        signal: AbortSignal;
    };
}) {
    const { ref, file, getBlob } = featureContext;

    const blob = await getBlob();
    const lines = (await blob.text()).split('\n');

    const header = document.createElement('p');
    header.textContent = `${file.filename} - ${lines.length} lines`;

    // Uploaded files are untrusted: use 'textContent' (not 'innerHTML') to display the contents
    const content = document.createElement('pre');
    content.textContent = lines
        .map((line, index) => `${index + 1}: ${line}`)
        .join('\n');

    ref.replaceChildren(header, content);

    // Return a cleanup function, which is called when the viewer is closed
    return () => ref.replaceChildren();
}
