function makeTheme({ name, type, bg, fg, soft, muted, line }) {
  return {
    name,
    type,
    semanticHighlighting: false,
    colors: {
      foreground: fg,
      'editor.foreground': fg,
      'editor.background': bg,
      'editor.selectionBackground': type === 'dark' ? '#f3eee326' : '#0b0b0b26',
      'editorLineNumber.foreground': muted,
      'editorLineNumber.activeForeground': fg,
      'terminal.foreground': fg,
      'terminal.background': bg,
      'titleBar.activeBackground': bg,
      'titleBar.activeForeground': fg,
      'editorGroupHeader.tabsBackground': bg,
      'tab.activeBackground': bg,
      'tab.activeForeground': fg,
      'tab.inactiveBackground': bg,
      'tab.inactiveForeground': muted,
      'button.background': fg,
      'button.foreground': bg,
      'scrollbarSlider.background': type === 'dark' ? '#f3eee322' : '#0b0b0b22',
      'scrollbarSlider.hoverBackground': type === 'dark' ? '#f3eee344' : '#0b0b0b44',
    },
    tokenColors: [
      { settings: { foreground: fg, background: bg } },
      {
        scope: ['comment', 'punctuation.definition.comment', 'string.comment'],
        settings: { foreground: muted, fontStyle: 'italic' },
      },
      {
        scope: ['keyword', 'storage', 'storage.type', 'keyword.control', 'keyword.other', 'meta.preprocessor', 'meta.import'],
        settings: { foreground: fg, fontStyle: 'bold' },
      },
      {
        scope: ['keyword.operator', 'punctuation.accessor', 'punctuation', 'meta.brace'],
        settings: { foreground: line },
      },
      {
        scope: ['string', 'string.quoted', 'string.template', 'markup.inline.raw', 'punctuation.definition.string'],
        settings: { foreground: soft },
      },
      {
        scope: ['constant', 'constant.numeric', 'constant.language', 'constant.character', 'support.constant'],
        settings: { foreground: fg, fontStyle: 'bold' },
      },
      {
        scope: ['entity.name.function', 'support.function', 'meta.function-call', 'variable.function'],
        settings: { foreground: fg },
      },
      {
        scope: ['entity.name.type', 'entity.name.class', 'support.type', 'support.class', 'entity.name.tag'],
        settings: { foreground: fg, fontStyle: 'bold' },
      },
      {
        scope: ['variable', 'variable.parameter', 'variable.other', 'meta.property-name', 'support.type.property-name'],
        settings: { foreground: soft },
      },
      {
        scope: ['markup.heading', 'markup.bold'],
        settings: { foreground: fg, fontStyle: 'bold' },
      },
      {
        scope: ['markup.italic'],
        settings: { foreground: soft, fontStyle: 'italic' },
      },
      {
        scope: ['invalid', 'invalid.illegal'],
        settings: { foreground: fg, fontStyle: 'underline' },
      },
    ],
  };
}

export const ragInkLight = makeTheme({
  name: 'RAG Ink Light',
  type: 'light',
  bg: '#efe9dc',
  fg: '#0b0b0b',
  soft: '#3d3830',
  muted: '#6d665b',
  line: '#8b8376',
});

export const ragInkDark = makeTheme({
  name: 'RAG Ink Dark',
  type: 'dark',
  bg: '#1a1815',
  fg: '#f3eee3',
  soft: '#d4cdc0',
  muted: '#a69e90',
  line: '#8a8274',
});
