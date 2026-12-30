import { render } from 'pele';

function replaceMermaidNodes(node) {
  if (!Array.isArray(node.children)) return;

  for (let index = 0; index < node.children.length; index += 1) {
    const child = node.children[index];

    if (child.type === 'code' && child.lang === 'mermaid') {
      try {
        const { svg } = render(child.value, {
          fontFamily: "'Inter Variable', Inter, sans-serif",
          fontFamilyMono: "'JetBrains Mono Variable', monospace",
          fontSize: 15,
          padding: 18,
        });
        node.children[index] = {
          type: 'html',
          value: `<figure class="rag-diagram not-content">${svg}</figure>`,
        };
      } catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        throw new Error(`Failed to render Mermaid diagram: ${message}`);
      }
      continue;
    }

    replaceMermaidNodes(child);
  }
}

export default function remarkMermaidPele() {
  return (tree) => {
    replaceMermaidNodes(tree);
  };
}
