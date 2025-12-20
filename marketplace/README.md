# CORD Marketplace - Agent & Protocol Hub

<div align="center">
  <h3>🎯 Discover, Share, and Deploy Pre-Built AI Agents</h3>
  <p>A beautiful marketplace for CORD agents, protocols, and swarms</p>
</div>

## Features

### 🔍 **Browse & Discover**
- Comprehensive catalog of agents, protocols, and swarms
- Category-based browsing
- Advanced search and filtering
- Sort by downloads, ratings, or name
- Verified publisher badges

### 📝 **Detailed Item Pages**
- Full code preview with syntax highlighting
- Markdown documentation
- Installation instructions
- Author information
- Download statistics and ratings
- Tag-based discovery

### 🚀 **Publish Your Work**
- Easy-to-use publishing form
- Support for agents, protocols, and swarms
- Markdown documentation editor
- Code validation
- Pricing options (free or paid)

### 🎨 **Beautiful UI**
- Modern dark theme
- Smooth animations with Framer Motion
- Responsive design
- Intuitive navigation
- Professional code highlighting

## Getting Started

### Installation

```bash
cd marketplace
npm install
```

### Running the Marketplace

```bash
npm start
```

The marketplace will open at `http://localhost:3000`

### Building for Production

```bash
npm run build
```

## Pages

### Home Page (`/`)
- Hero section with marketplace statistics
- Category browser
- Featured agents, protocols, and swarms
- Quick navigation to all sections

### Agents Page (`/agents`)
- Complete catalog of available agents
- Filter by category, verified status, or price
- Sort by downloads, rating, or name
- Grid layout with detailed cards

### Protocols Page (`/protocols`)
- Browse coordination protocols
- Sort and filter options
- Detailed protocol information

### Swarms Page (`/swarms`)
- Complete multi-agent workflows
- Agent count display
- Category filtering

### Detail Page (`/item/:type/:id`)
- Full item information
- Tabbed interface (Code / Documentation)
- Syntax-highlighted code preview
- Copy-to-clipboard functionality
- Installation button
- Author and metadata

### Publish Page (`/publish`)
- Multi-step publishing form
- Code editor with syntax highlighting
- Markdown documentation editor
- Category and tag selection
- Pricing options

## Data Structure

### Agent

```javascript
{
  id: 'agent-1',
  name: 'Research Assistant',
  description: 'Intelligent research agent...',
  author: 'CORD Team',
  category: 'Research',
  model: 'gpt-4',
  downloads: 1250,
  rating: 4.8,
  price: 'Free',
  tags: ['research', 'analysis'],
  verified: true,
  code: '...', // CORD code
  readme: '...' // Markdown documentation
}
```

### Protocol

```javascript
{
  id: 'protocol-1',
  name: 'Debate Protocol',
  description: 'Turn-based debate system...',
  author: 'CORD Team',
  category: 'Coordination',
  downloads: 580,
  rating: 4.7,
  price: 'Free',
  tags: ['debate', 'consensus'],
  verified: true,
  code: '...',
  readme: '...'
}
```

### Swarm

```javascript
{
  id: 'swarm-1',
  name: 'Research Pipeline',
  description: 'Complete research workflow...',
  author: 'CORD Team',
  category: 'Research',
  agents: 3,
  downloads: 450,
  rating: 4.8,
  price: 'Free',
  tags: ['research', 'pipeline'],
  verified: true,
  code: '...',
  readme: '...'
}
```

## Technology Stack

- **React 18** - UI framework
- **React Router 6** - Navigation
- **Framer Motion** - Animations
- **React Icons** - Icon library
- **React Markdown** - Markdown rendering
- **React Syntax Highlighter** - Code highlighting
- **Emotion** - CSS-in-JS styling

## Customization

### Adding New Items

Edit `src/data/marketplaceData.js`:

```javascript
export const agents = [
  {
    id: 'agent-new',
    name: 'My Agent',
    // ... other fields
  },
  // ... more agents
];
```

### Customizing Categories

```javascript
export const categories = [
  { name: 'Research', icon: '🔍', count: 45 },
  { name: 'Custom', icon: '✨', count: 10 },
  // ... more categories
];
```

### Styling

The marketplace uses a dark theme with purple accents. To customize:

1. **Primary Color**: Change `#667eea` throughout CSS files
2. **Background**: Modify `#0a0a0a` and `#1a1a1a`
3. **Borders**: Adjust `#2a2a2a` and `#3a3a3a`

## Backend Integration

To connect to a real backend:

### 1. Create API Service

```javascript
// src/services/api.js
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL;

export const getAgents = async () => {
  const response = await axios.get(`${API_URL}/agents`);
  return response.data;
};

export const publishItem = async (data) => {
  const response = await axios.post(`${API_URL}/publish`, data);
  return response.data;
};
```

### 2. Update Components

```javascript
import { getAgents } from '../services/api';

function AgentsPage() {
  const [agents, setAgents] = useState([]);
  
  useEffect(() => {
    getAgents().then(setAgents);
  }, []);
  
  // ... rest of component
}
```

### 3. Environment Variables

Create `.env`:

```
REACT_APP_API_URL=http://localhost:8000/api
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
"homepage": "https://yourusername.github.io/cord-marketplace",
"scripts": {
  "predeploy": "npm run build",
  "deploy": "gh-pages -d build"
}

npm run deploy
```

## Features Roadmap

### Phase 1 (Current)
- [x] Browse agents, protocols, swarms
- [x] Detailed item pages
- [x] Publishing interface
- [x] Search and filtering
- [x] Responsive design

### Phase 2 (Planned)
- [ ] User authentication
- [ ] Real backend integration
- [ ] User profiles and dashboards
- [ ] Reviews and comments
- [ ] Version management
- [ ] Download tracking

### Phase 3 (Future)
- [ ] Payment processing
- [ ] Analytics dashboard
- [ ] API access
- [ ] Webhooks
- [ ] CI/CD integration
- [ ] Automated testing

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
  <p>🎯 Making Agent Coordination Accessible to Everyone</p>
</div>
