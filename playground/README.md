# CORD Playground - Interactive Web IDE

<div align="center">
  <h3>🎯 Write, Validate, and Run CORD Swarms in Your Browser</h3>
  <p>A modern, feature-rich IDE for multi-agent AI coordination</p>
</div>

## Features

### 📝 **Monaco Editor Integration**
- Full-featured code editor (same as VS Code)
- Syntax highlighting for CORD language
- Auto-completion and IntelliSense
- Minimap for easy navigation
- Line numbers and code folding

### ✅ **Real-Time Validation**
- Instant syntax checking as you type
- Error and warning detection
- Helpful suggestions for fixes
- Visual indicators in the editor

### 🚀 **Interactive Execution**
- Run CORD swarms directly in the browser
- Real-time output logs with timestamps
- Color-coded log levels (info, success, error, warning)
- Execution metrics and statistics

### 📚 **Example Library**
- Pre-built examples to get started quickly
- Hello World - Simple greeting agent
- Research Pipeline - Multi-agent workflow
- Parallel Processing - Concurrent execution
- Conditional Routing - Decision-based branching
- Human-in-the-Loop - Approval workflows

### 💾 **File Management**
- Save CORD files to disk
- Load existing .cord files
- Download your swarm definitions

### 🎨 **Beautiful UI**
- Dark theme optimized for coding
- Split-pane layout with resizable panels
- Responsive design
- Smooth animations and transitions

## Getting Started

### Installation

```bash
cd playground
npm install
```

### Running the Playground

```bash
npm start
```

The playground will open at `http://localhost:3000`

### Building for Production

```bash
npm run build
```

The optimized build will be in the `build/` directory.

## Usage

### 1. Write Your CORD Code

Use the Monaco editor to write your swarm definitions. The editor provides:
- Syntax highlighting
- Auto-indentation
- Bracket matching
- Code folding

### 2. Validate Your Code

The playground automatically validates your code as you type. Check the **Validation** tab to see:
- Syntax errors
- Semantic issues
- Warnings and suggestions

### 3. Run Your Swarm

Click the **Run** button to execute your swarm. The **Output** tab shows:
- Execution logs in real-time
- Agent activity
- Success/error messages
- Final results

### 4. View Metrics

The **Metrics** tab displays:
- Execution time
- Cost breakdown
- Agent performance
- Resource usage

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Cmd/Ctrl + S` | Save file |
| `Cmd/Ctrl + O` | Open file |
| `Cmd/Ctrl + Enter` | Run swarm |
| `Cmd/Ctrl + /` | Toggle comment |
| `Cmd/Ctrl + F` | Find |
| `Cmd/Ctrl + H` | Find and replace |

## Architecture

### Components

```
playground/
├── src/
│   ├── components/
│   │   ├── ExampleSelector.js    # Example dropdown menu
│   │   ├── OutputPanel.js        # Execution output display
│   │   └── ValidationPanel.js    # Error/warning display
│   ├── utils/
│   │   ├── cordEngine.js         # CORD validation & execution
│   │   └── examples.js           # Example code library
│   ├── App.js                    # Main application
│   └── index.js                  # Entry point
└── package.json
```

### Technology Stack

- **React 18** - UI framework
- **Monaco Editor** - Code editor (VS Code engine)
- **React Split Pane** - Resizable panels
- **React Icons** - Icon library
- **Emotion** - CSS-in-JS styling

## Integration with CORD Runtime

The playground currently uses a mock execution engine for demonstration purposes. To connect to the actual CORD runtime:

1. Update `src/utils/cordEngine.js` to call the CORD API
2. Configure the backend endpoint in environment variables
3. Implement WebSocket connection for real-time logs

```javascript
// Example integration
export async function executeCord(code, onLog) {
  const response = await fetch('http://localhost:8000/api/execute', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code })
  });
  
  // Stream logs via WebSocket
  const ws = new WebSocket('ws://localhost:8000/logs');
  ws.onmessage = (event) => {
    const log = JSON.parse(event.data);
    onLog(log);
  };
  
  return await response.json();
}
```

## Customization

### Adding New Examples

Edit `src/utils/examples.js`:

```javascript
export const EXAMPLES = [
  {
    title: "My Example",
    description: "Description here",
    code: `# Your CORD code here`
  },
  // ... more examples
];
```

### Customizing the Theme

Edit the Monaco theme in `src/App.js`:

```javascript
monaco.editor.defineTheme('cord-dark', {
  base: 'vs-dark',
  inherit: true,
  rules: [
    { token: 'keyword', foreground: 'YOUR_COLOR' },
    // ... more rules
  ]
});
```

### Adding Validation Rules

Edit `src/utils/cordEngine.js`:

```javascript
export function validateCord(code) {
  // Add your validation logic
  if (/* condition */) {
    errors.push({
      message: 'Error message',
      line: lineNumber,
      suggestion: 'How to fix it'
    });
  }
}
```

## Deployment

### Deploy to Vercel

```bash
npm install -g vercel
vercel
```

### Deploy to Netlify

```bash
npm run build
netlify deploy --prod --dir=build
```

### Deploy to GitHub Pages

```bash
npm install --save-dev gh-pages

# Add to package.json:
"homepage": "https://yourusername.github.io/cord-playground",
"scripts": {
  "predeploy": "npm run build",
  "deploy": "gh-pages -d build"
}

npm run deploy
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: [Report a bug](https://github.com/yourusername/cord/issues)
- Documentation: [Read the docs](https://cord-lang.org/docs)
- Community: [Join Discord](https://discord.gg/cord)

---

<div align="center">
  <p>Built with ❤️ by the CORD Team</p>
  <p>🎯 Making Agent Coordination a First-Class Citizen</p>
</div>
