# CORD Visualizer

An interactive React-based visualization tool for CORD multi-agent swarms.

## Features

- 📊 **Interactive Graph Visualization** - View your swarm topology with React Flow
- 🎨 **Beautiful UI** - Modern dark theme with smooth animations
- 🔍 **Real-time Monitoring** - Watch agent execution in real-time
- 📝 **Detailed Information** - Inspect agents, swarms, and connections
- 📁 **File Upload** - Load any .cord file for visualization
- 📊 **Execution Metrics** - Track performance, costs, and logs

## Installation

```bash
cd visualizer
npm install
```

## Usage

### Development Mode

```bash
npm start
```

Opens the visualizer at [http://localhost:3000](http://localhost:3000)

### Production Build

```bash
npm run build
```

Creates an optimized production build in the `build/` folder.

## How to Use

1. **Load a CORD File**
   - Click the "Load CORD File" button in the header
   - Select any `.cord` file from the examples folder
   - The swarm will be automatically visualized

2. **Explore the Graph**
   - **Zoom**: Use mouse wheel or controls
   - **Pan**: Click and drag the background
   - **Select**: Click on any node to see details
   - **Minimap**: Use the minimap for navigation

3. **View Information**
   - **Sidebar**: Shows swarm overview and selected node details
   - **Legend**: Explains node colors and states
   - **Execution Panel**: Displays real-time execution status (when running)

## Node Types

### Agent Nodes (Blue)
- Display agent name, model, role
- Show timeout, budget, and retry settings
- Indicate execution status with colors
- Show progress bar when running

### Swarm Nodes (Red)
- Display swarm name
- Show agent count and flow type
- Larger size to distinguish from agents

## Execution States

- **Idle** (Blue) - Agent is ready
- **Running** (Yellow) - Agent is executing
- **Completed** (Green) - Agent finished successfully
- **Error** (Red) - Agent encountered an error
- **Pending** (Gray) - Agent is waiting

## Technology Stack

- **React 18** - UI framework
- **React Flow** - Graph visualization
- **Dagre** - Automatic graph layout
- **Emotion** - CSS-in-JS styling
- **Axios** - HTTP client (for future API integration)

## File Structure

```
visualizer/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   ├── AgentNode.js        # Agent node component
│   │   ├── SwarmNode.js        # Swarm node component
│   │   ├── FileUploader.js     # File upload component
│   │   ├── SwarmInfo.js        # Information sidebar
│   │   └── ExecutionPanel.js   # Execution monitoring
│   ├── utils/
│   │   └── parser.js           # CORD file parser
│   ├── App.js                  # Main application
│   ├── App.css                 # Application styles
│   ├── index.js                # Entry point
│   └── index.css               # Global styles
├── package.json
└── README.md
```

## Future Enhancements

- [ ] Real-time WebSocket connection to CORD runtime
- [ ] Interactive editing of swarm topology
- [ ] Export visualizations as images
- [ ] Time-travel debugging
- [ ] Performance profiling
- [ ] Cost analysis charts
- [ ] Agent communication logs
- [ ] Collaborative viewing

## Integration with CORD CLI

The visualizer can be launched from the CORD CLI:

```bash
cord visualize my_swarm.cord --web
```

This will:
1. Parse the CORD file
2. Start the visualizer server
3. Open the browser automatically
4. Load the swarm visualization

## Contributing

Contributions are welcome! Please see the main CONTRIBUTING.md file.

## License

MIT License - see LICENSE file for details.
