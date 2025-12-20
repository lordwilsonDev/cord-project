import React, { useState, useRef, useEffect } from 'react';
import Editor from '@monaco-editor/react';
import SplitPane from 'react-split-pane';
import { FaPlay, FaStop, FaSave, FaFolderOpen, FaDownload, FaCode, FaTerminal, FaChartLine, FaEye } from 'react-icons/fa';
import './App.css';
import ExampleSelector from './components/ExampleSelector';
import OutputPanel from './components/OutputPanel';
import ValidationPanel from './components/ValidationPanel';
import ExecutionViewer from './components/ExecutionViewer';
import { validateCord, executeCord } from './utils/cordEngine';

const DEFAULT_CODE = `# Welcome to CORD Playground!
# Write your multi-agent coordination logic here

swarm "hello_world" {
  memory {
    message: string
  }

  flow {
    # Simple greeting agent
    greeting = greeter.say_hello()
    memory.message = greeting
  }

  policy {
    on_error = "retry"
    max_retries = 3
  }
}

agent "greeter" {
  model = "gpt-4"
  role = "Friendly Assistant"
  
  interface {
    output = string
  }
  
  constraints {
    timeout = "10s"
    budget = "$0.10"
  }
}
`;

function App() {
  const [code, setCode] = useState(DEFAULT_CODE);
  const [output, setOutput] = useState([]);
  const [validation, setValidation] = useState({ valid: true, errors: [], warnings: [] });
  const [isRunning, setIsRunning] = useState(false);
  const [activeTab, setActiveTab] = useState('output'); // output, validation, metrics, execution
  const [executionState, setExecutionState] = useState({
    status: 'idle',
    agents: [],
    totalCost: '$0.00',
    apiCalls: 0
  });
  const editorRef = useRef(null);

  // Auto-validate on code change
  useEffect(() => {
    const timer = setTimeout(() => {
      const result = validateCord(code);
      setValidation(result);
    }, 500);
    return () => clearTimeout(timer);
  }, [code]);

  const handleEditorDidMount = (editor, monaco) => {
    editorRef.current = editor;
    
    // Register CORD language
    monaco.languages.register({ id: 'cord' });
    
    // Define CORD syntax highlighting
    monaco.languages.setMonarchTokensProvider('cord', {
      keywords: [
        'swarm', 'agent', 'protocol', 'flow', 'memory', 'policy', 'interface',
        'constraints', 'input', 'output', 'model', 'role', 'timeout', 'budget',
        'retries', 'on_error', 'match', 'case', 'parallel', 'sequential',
        'if', 'else', 'for', 'while', 'return', 'break', 'continue'
      ],
      operators: ['->', '=>', '=', '+', '-', '*', '/', '%', '==', '!=', '<', '>', '<=', '>='],
      symbols: /[=><!~?:&|+\-*\/\^%]+/,
      tokenizer: {
        root: [
          [/[a-z_$][\w$]*/, {
            cases: {
              '@keywords': 'keyword',
              '@default': 'identifier'
            }
          }],
          [/[A-Z][\w\$]*/, 'type.identifier'],
          [/"([^"\\]|\\.)*$/, 'string.invalid'],
          [/"/, 'string', '@string'],
          [/#.*$/, 'comment'],
          [/\d+/, 'number'],
          [/@symbols/, {
            cases: {
              '@operators': 'operator',
              '@default': ''
            }
          }]
        ],
        string: [
          [/[^\\"]+/, 'string'],
          [/\\./, 'string.escape'],
          [/"/, 'string', '@pop']
        ]
      }
    });

    // Define theme
    monaco.editor.defineTheme('cord-dark', {
      base: 'vs-dark',
      inherit: true,
      rules: [
        { token: 'keyword', foreground: 'C586C0', fontStyle: 'bold' },
        { token: 'string', foreground: 'CE9178' },
        { token: 'comment', foreground: '6A9955', fontStyle: 'italic' },
        { token: 'number', foreground: 'B5CEA8' },
        { token: 'operator', foreground: 'D4D4D4' },
        { token: 'type.identifier', foreground: '4EC9B0' }
      ],
      colors: {
        'editor.background': '#1e1e1e',
        'editor.foreground': '#d4d4d4'
      }
    });
    
    monaco.editor.setTheme('cord-dark');
  };

  const handleRun = async () => {
    setIsRunning(true);
    setOutput([{ type: 'info', message: '🚀 Starting CORD execution...', timestamp: new Date() }]);
    setActiveTab('execution');
    
    // Initialize execution state
    setExecutionState({
      status: 'running',
      agents: [],
      totalCost: '$0.00',
      apiCalls: 0
    });

    try {
      const result = await executeCord(code, (log) => {
        setOutput(prev => [...prev, log]);
      }, (state) => {
        setExecutionState(state);
      });
      
      setOutput(prev => [...prev, { 
        type: 'success', 
        message: '✅ Execution completed successfully', 
        timestamp: new Date(),
        data: result
      }]);
      
      setExecutionState(prev => ({
        ...prev,
        status: 'completed'
      }));
    } catch (error) {
      setOutput(prev => [...prev, { 
        type: 'error', 
        message: `❌ Execution failed: ${error.message}`, 
        timestamp: new Date() 
      }]);
      
      setExecutionState(prev => ({
        ...prev,
        status: 'error'
      }));
    } finally {
      setIsRunning(false);
    }
  };

  const handleStop = () => {
    setIsRunning(false);
    setOutput(prev => [...prev, { 
      type: 'warning', 
      message: '⏹️ Execution stopped by user', 
      timestamp: new Date() 
    }]);
    setExecutionState(prev => ({
      ...prev,
      status: 'idle'
    }));
  };

  const handlePause = () => {
    setExecutionState(prev => ({
      ...prev,
      status: 'paused'
    }));
    setOutput(prev => [...prev, { 
      type: 'warning', 
      message: '⏸️ Execution paused', 
      timestamp: new Date() 
    }]);
  };

  const handleResume = () => {
    setExecutionState(prev => ({
      ...prev,
      status: 'running'
    }));
    setOutput(prev => [...prev, { 
      type: 'info', 
      message: '▶️ Execution resumed', 
      timestamp: new Date() 
    }]);
  };

  const handleSave = () => {
    const blob = new Blob([code], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'swarm.cord';
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleLoad = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => setCode(e.target.result);
      reader.readAsText(file);
    }
  };

  const handleExampleSelect = (exampleCode) => {
    setCode(exampleCode);
  };

  return (
    <div className="app">
      <header className="header">
        <div className="header-left">
          <h1>🎯 CORD Playground</h1>
          <span className="subtitle">Interactive IDE for Multi-Agent Coordination</span>
        </div>
        <div className="header-right">
          <ExampleSelector onSelect={handleExampleSelect} />
          <button className="btn btn-secondary" onClick={() => document.getElementById('file-input').click()}>
            <FaFolderOpen /> Open
          </button>
          <input 
            id="file-input" 
            type="file" 
            accept=".cord" 
            style={{ display: 'none' }} 
            onChange={handleLoad}
          />
          <button className="btn btn-secondary" onClick={handleSave}>
            <FaSave /> Save
          </button>
          {isRunning ? (
            <button className="btn btn-danger" onClick={handleStop}>
              <FaStop /> Stop
            </button>
          ) : (
            <button 
              className="btn btn-primary" 
              onClick={handleRun}
              disabled={!validation.valid}
            >
              <FaPlay /> Run
            </button>
          )}
        </div>
      </header>

      <SplitPane split="horizontal" defaultSize="60%" minSize={200}>
        <div className="editor-container">
          <div className="editor-header">
            <FaCode /> Editor
            {!validation.valid && (
              <span className="validation-badge error">
                {validation.errors.length} error(s)
              </span>
            )}
            {validation.warnings.length > 0 && (
              <span className="validation-badge warning">
                {validation.warnings.length} warning(s)
              </span>
            )}
          </div>
          <Editor
            height="100%"
            language="cord"
            value={code}
            onChange={setCode}
            onMount={handleEditorDidMount}
            options={{
              minimap: { enabled: true },
              fontSize: 14,
              lineNumbers: 'on',
              scrollBeyondLastLine: false,
              automaticLayout: true,
              tabSize: 2,
              wordWrap: 'on'
            }}
          />
        </div>

        <div className="bottom-panel">
          <div className="panel-tabs">
            <button 
              className={`tab ${activeTab === 'execution' ? 'active' : ''}`}
              onClick={() => setActiveTab('execution')}
            >
              <FaEye /> Execution
            </button>
            <button 
              className={`tab ${activeTab === 'output' ? 'active' : ''}`}
              onClick={() => setActiveTab('output')}
            >
              <FaTerminal /> Output
            </button>
            <button 
              className={`tab ${activeTab === 'validation' ? 'active' : ''}`}
              onClick={() => setActiveTab('validation')}
            >
              <FaCode /> Validation
              {!validation.valid && <span className="badge">{validation.errors.length}</span>}
            </button>
            <button 
              className={`tab ${activeTab === 'metrics' ? 'active' : ''}`}
              onClick={() => setActiveTab('metrics')}
            >
              <FaChartLine /> Metrics
            </button>
          </div>

          <div className="panel-content">
            {activeTab === 'execution' && (
              <ExecutionViewer 
                executionState={executionState} 
                onPause={handlePause}
                onResume={handleResume}
              />
            )}
            {activeTab === 'output' && <OutputPanel output={output} />}
            {activeTab === 'validation' && <ValidationPanel validation={validation} />}
            {activeTab === 'metrics' && (
              <div className="metrics-panel">
                <p>Execution metrics will appear here during runtime...</p>
              </div>
            )}
          </div>
        </div>
      </SplitPane>
    </div>
  );
}

export default App;
