# Real-Time Execution Viewer

## Overview

The Real-Time Execution Viewer provides live monitoring and visualization of CORD swarm execution. It displays agent status, progress, metrics, and allows interactive control of the execution flow.

## Features

### 👁️ **Live Status Monitoring**
- Real-time execution status (idle, running, paused, completed, error)
- Visual status indicators with color coding
- Elapsed time counter with millisecond precision
- Animated status icons

### 📊 **Progress Tracking**
- Overall swarm progress bar
- Individual agent progress indicators
- Percentage completion display
- Smooth progress animations

### 🤖 **Agent Monitoring**
- Individual agent cards with detailed information
- Agent status (pending, running, completed, error)
- Model information
- Execution duration
- Cost per agent
- Error messages with warnings

### 📊 **Execution Metrics**
- Total agents count
- Completed agents
- Running agents
- Failed agents
- Total cost tracking
- API calls counter

### ⏯️ **Interactive Controls**
- Pause execution button
- Resume execution button
- Real-time control feedback

## Usage

### Accessing the Viewer

1. Write your CORD code in the editor
2. Click the **Run** button
3. The **Execution** tab will automatically open
4. Watch your swarm execute in real-time

### Understanding the Interface

#### Status Indicator

The status indicator shows the current execution state:

- **🕒 IDLE** (Gray) - No execution in progress
- **⚡ RUNNING** (Blue) - Swarm is executing
- **⏸️ PAUSED** (Orange) - Execution is paused
- **✅ COMPLETED** (Green) - Execution finished successfully
- **❌ ERROR** (Red) - Execution failed

#### Progress Bar

The overall progress bar shows:
- Percentage of agents completed
- Visual fill animation
- Real-time updates as agents complete

#### Agent Cards

Each agent card displays:

```
⚡ agent_name                    RUNNING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 60%

Model:    gpt-4
Duration: 2.3s
Cost:     $0.15
```

#### Metrics Grid

The metrics section shows:

| Metric | Description |
|--------|-------------|
| 🤖 Total Agents | Number of agents in the swarm |
| ✅ Completed | Agents that finished successfully |
| ⚡ Running | Agents currently executing |
| ❌ Failed | Agents that encountered errors |
| 💰 Total Cost | Cumulative cost of all API calls |
| 📡 API Calls | Total number of API requests made |

### Interactive Controls

#### Pause Execution

Click the **Pause** button (⏸️) to temporarily halt execution:
- Current agent will complete
- Subsequent agents will wait
- State is preserved
- Can be resumed at any time

#### Resume Execution

Click the **Resume** button (▶️) to continue execution:
- Picks up where it left off
- No data loss
- Seamless continuation

## Technical Details

### State Management

The execution viewer maintains state for:

```javascript
{
  status: 'idle' | 'running' | 'paused' | 'completed' | 'error',
  agents: [
    {
      name: string,
      status: 'pending' | 'running' | 'completed' | 'error',
      model: string,
      progress: number,  // 0-100
      duration: string,  // e.g., "2.3s"
      cost: string,      // e.g., "$0.15"
      error: string | null
    }
  ],
  totalCost: string,
  apiCalls: number
}
```

### Real-Time Updates

The viewer receives updates through callbacks:

```javascript
executeCord(code, onLog, onStateUpdate)
```

- `onLog`: Receives log messages for the Output panel
- `onStateUpdate`: Receives execution state updates for the Viewer

### Progress Simulation

For each agent:
1. Status changes to 'running'
2. Progress updates from 0% to 100% in increments
3. Duration and cost are calculated
4. Status changes to 'completed'
5. Metrics are updated

### Timer Implementation

The elapsed time counter:
- Updates every 100ms
- Displays format: `X.Xs`
- Pauses when execution is paused
- Resets on new execution

## Styling

### Color Scheme

| Element | Color | Usage |
|---------|-------|-------|
| Blue (#2196f3) | Running state | Active execution |
| Green (#4caf50) | Success state | Completed agents |
| Red (#f44336) | Error state | Failed agents |
| Orange (#ff9800) | Warning state | Paused execution |
| Gray (#888) | Idle state | Waiting/pending |

### Animations

- **Spinning Icon**: Rotating animation for running status
- **Progress Fill**: Smooth width transition (0.3s ease)
- **Card Hover**: Background and border color transitions

### Responsive Design

- Metrics grid adapts to available width
- Minimum card width: 150px
- Auto-fit layout for different screen sizes

## Integration Example

### Basic Integration

```javascript
import ExecutionViewer from './components/ExecutionViewer';

function App() {
  const [executionState, setExecutionState] = useState({
    status: 'idle',
    agents: [],
    totalCost: '$0.00',
    apiCalls: 0
  });

  const handleRun = async () => {
    await executeCord(code, onLog, (state) => {
      setExecutionState(state);
    });
  };

  return (
    <ExecutionViewer 
      executionState={executionState}
      onPause={handlePause}
      onResume={handleResume}
    />
  );
}
```

### Custom State Updates

```javascript
// Update specific agent
setExecutionState(prev => ({
  ...prev,
  agents: prev.agents.map((agent, i) => 
    i === agentIndex 
      ? { ...agent, status: 'running', progress: 50 }
      : agent
  )
}));

// Update metrics
setExecutionState(prev => ({
  ...prev,
  totalCost: '$1.25',
  apiCalls: prev.apiCalls + 1
}));
```

## Best Practices

### Performance

1. **Throttle Updates**: Don't update state more than 10 times per second
2. **Batch Updates**: Combine multiple state changes into one update
3. **Memoization**: Use React.memo for agent cards if list is large

### User Experience

1. **Visual Feedback**: Always show status changes immediately
2. **Error Handling**: Display clear error messages with suggestions
3. **Progress Indication**: Show progress for long-running operations
4. **Responsive Controls**: Disable buttons when actions are not available

### Accessibility

1. **Color + Icons**: Use both color and icons for status
2. **Tooltips**: Add title attributes to buttons
3. **Keyboard Support**: Ensure buttons are keyboard accessible
4. **Screen Readers**: Use semantic HTML and ARIA labels

## Future Enhancements

### Planned Features

- [ ] **Timeline View**: Visual timeline of agent execution
- [ ] **Network Graph**: Interactive graph showing agent dependencies
- [ ] **Log Filtering**: Filter logs by agent or severity
- [ ] **Export Results**: Download execution report as JSON/CSV
- [ ] **Comparison Mode**: Compare multiple execution runs
- [ ] **Performance Profiling**: Detailed performance metrics
- [ ] **Cost Prediction**: Estimate cost before execution
- [ ] **Replay Mode**: Replay past executions

### Advanced Features

- **WebSocket Integration**: Real-time updates from backend
- **Distributed Tracing**: Integration with OpenTelemetry
- **Custom Metrics**: User-defined metrics and dashboards
- **Alerting**: Notifications for errors or thresholds
- **Historical Data**: Store and analyze past executions

## Troubleshooting

### Common Issues

**Issue**: Execution viewer not updating
- **Solution**: Ensure `onStateUpdate` callback is being called
- **Check**: Verify state updates in React DevTools

**Issue**: Progress bar stuck at 0%
- **Solution**: Check that agents array is populated
- **Check**: Verify agent status is being updated

**Issue**: Metrics not displaying
- **Solution**: Ensure totalCost and apiCalls are strings/numbers
- **Check**: Verify state structure matches expected format

**Issue**: Pause/Resume not working
- **Solution**: Implement pause logic in execution engine
- **Check**: Verify callbacks are connected properly

## Support

For issues or questions:
- Check the [main documentation](../README.md)
- Review [example code](../src/utils/cordEngine.js)
- Open an issue on GitHub

---

<div align="center">
  <p>👁️ Real-Time Visibility into Your Agent Swarms</p>
</div>
