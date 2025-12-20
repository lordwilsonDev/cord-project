#!/usr/bin/env python3
"""CORD Command-Line Interface

Main CLI entry point for CORD operations.
"""

import sys
import argparse
import json
import logging
from pathlib import Path
from typing import Optional

from ..compiler.parser import CordParser
from ..compiler.validator import CordValidator
from ..compiler.type_system import TypeRegistry

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('cord.cli')


def cmd_compile(args):
    """Compile a CORD file"""
    logger.info(f"Compiling {args.file}")
    
    try:
        # Parse the file
        parser = CordParser()
        ast = parser.parse_file(args.file)
        
        logger.info("✓ Parsing successful")
        
        # Validate
        if not args.no_validate:
            validator = CordValidator()
            result = validator.validate(ast)
            
            if result.is_valid:
                logger.info("✓ Validation successful")
            else:
                logger.error("✗ Validation failed")
                print(result)
                return 1
        
        # Output AST if requested
        if args.output:
            output_path = Path(args.output)
            with open(output_path, 'w') as f:
                json.dump(str(ast), f, indent=2)
            logger.info(f"AST written to {output_path}")
        
        logger.info("Compilation complete!")
        return 0
    
    except Exception as e:
        logger.error(f"Compilation failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def cmd_validate(args):
    """Validate a CORD file"""
    logger.info(f"Validating {args.file}")
    
    try:
        # Parse the file
        parser = CordParser()
        ast = parser.parse_file(args.file)
        
        # Validate
        validator = CordValidator()
        result = validator.validate(ast)
        
        # Print results
        print("\n" + "="*60)
        print("VALIDATION RESULTS")
        print("="*60)
        print(result)
        print("="*60 + "\n")
        
        if result.is_valid:
            logger.info("✓ Validation passed")
            return 0
        else:
            logger.error("✗ Validation failed")
            return 1
    
    except Exception as e:
        logger.error(f"Validation failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def cmd_run(args):
    """Run a CORD swarm"""
    logger.info(f"Running {args.file}")
    
    try:
        # Parse the file
        parser = CordParser()
        ast = parser.parse_file(args.file)
        
        # Validate first
        validator = CordValidator()
        result = validator.validate(ast)
        
        if not result.is_valid:
            logger.error("Cannot run: validation failed")
            print(result)
            return 1
        
        # Parse input
        input_data = {}
        if args.input:
            try:
                input_data = json.loads(args.input)
            except json.JSONDecodeError:
                logger.error("Invalid JSON input")
                return 1
        
        # TODO: Implement actual execution
        # This would require setting up the runtime, agents, etc.
        logger.warning("Execution not yet implemented")
        logger.info("To run swarms, you need to:")
        logger.info("  1. Set up agent implementations")
        logger.info("  2. Configure the runtime environment")
        logger.info("  3. Provide necessary credentials/API keys")
        
        return 0
    
    except Exception as e:
        logger.error(f"Execution failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def cmd_visualize(args):
    """Visualize a CORD swarm topology"""
    logger.info(f"Visualizing {args.file}")
    
    try:
        # Parse the file
        parser = CordParser()
        ast = parser.parse_file(args.file)
        
        # Generate visualization
        logger.info("Generating visualization...")
        
        # Print a simple text-based visualization
        print("\n" + "="*60)
        print("SWARM TOPOLOGY")
        print("="*60)
        
        for definition in ast.definitions:
            if hasattr(definition, 'name'):
                print(f"\n{definition.node_type.value.upper()}: {definition.name}")
                
                if hasattr(definition, 'model'):
                    print(f"  Model: {definition.model}")
                
                if hasattr(definition, 'role'):
                    print(f"  Role: {definition.role}")
                
                if hasattr(definition, 'memory') and definition.memory:
                    print(f"  Memory Variables: {len(definition.memory.variables)}")
                
                if hasattr(definition, 'flow') and definition.flow:
                    print(f"  Flow Statements: {len(definition.flow.statements)}")
        
        print("\n" + "="*60 + "\n")
        
        # TODO: Generate graphical visualization (React Flow, Graphviz, etc.)
        logger.info("For graphical visualization, use: cord visualize --web <file>")
        
        return 0
    
    except Exception as e:
        logger.error(f"Visualization failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def cmd_init(args):
    """Initialize a new CORD project"""
    project_name = args.name or "my-cord-project"
    project_path = Path(project_name)
    
    if project_path.exists():
        logger.error(f"Directory {project_name} already exists")
        return 1
    
    logger.info(f"Creating new CORD project: {project_name}")
    
    # Create project structure
    project_path.mkdir()
    (project_path / "swarms").mkdir()
    (project_path / "agents").mkdir()
    (project_path / "schemas").mkdir()
    (project_path / "protocols").mkdir()
    
    # Create example files
    example_swarm = '''// Example CORD Swarm

agent "greeter" {
  model = "gpt-3.5-turbo"
  role  = "Friendly Greeter"
  
  interface {
    input  = string
    output = string
  }
  
  constraints {
    timeout = "30s"
    budget  = "$0.50"
    retries = 3
  }
}

swarm "hello_world" {
  memory {
    name: string
    greeting: string
  }

  flow {
    memory.greeting = greeter.greet(name=memory.name)
    return memory.greeting
  }
  
  policy {
    on_error = "retry_with_backoff"
    max_iterations = 5
  }
}
'''
    
    with open(project_path / "swarms" / "hello_world.cord", 'w') as f:
        f.write(example_swarm)
    
    # Create README
    readme = f'''# {project_name}

A CORD project for multi-agent coordination.

## Getting Started

1. Define your agents in the `agents/` directory
2. Create swarms in the `swarms/` directory
3. Define schemas in the `schemas/` directory
4. Compile and validate: `cord compile swarms/hello_world.cord`
5. Run your swarm: `cord run swarms/hello_world.cord --input '{{"{"name": "Alice"}}}'`

## Project Structure

```
{project_name}/
├── swarms/          # Swarm definitions
├── agents/          # Agent implementations
├── schemas/         # Data schemas
├── protocols/       # Custom protocols
└── README.md
```

## Documentation

See the [CORD documentation](https://github.com/yourusername/cord-project) for more information.
'''
    
    with open(project_path / "README.md", 'w') as f:
        f.write(readme)
    
    logger.info(f"✓ Project created at {project_path}")
    logger.info(f"\nNext steps:")
    logger.info(f"  cd {project_name}")
    logger.info(f"  cord compile swarms/hello_world.cord")
    
    return 0


def cmd_version(args):
    """Show CORD version"""
    print("CORD v0.1.0")
    print("Coordination of Resilient Decentralized Intelligence")
    return 0


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        prog='cord',
        description='CORD - Coordination of Resilient Decentralized Intelligence',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  cord init my-project              Create a new CORD project
  cord compile swarm.cord           Compile a CORD file
  cord validate swarm.cord          Validate a CORD file
  cord run swarm.cord --input '{}'  Run a CORD swarm
  cord visualize swarm.cord         Visualize swarm topology
        '''
    )
    
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='Enable verbose output')
    parser.add_argument('--version', action='store_true',
                       help='Show version information')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Init command
    init_parser = subparsers.add_parser('init', help='Initialize a new CORD project')
    init_parser.add_argument('name', nargs='?', help='Project name')
    
    # Compile command
    compile_parser = subparsers.add_parser('compile', help='Compile a CORD file')
    compile_parser.add_argument('file', help='CORD file to compile')
    compile_parser.add_argument('-o', '--output', help='Output file for AST')
    compile_parser.add_argument('--no-validate', action='store_true',
                               help='Skip validation')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate a CORD file')
    validate_parser.add_argument('file', help='CORD file to validate')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Run a CORD swarm')
    run_parser.add_argument('file', help='CORD file to run')
    run_parser.add_argument('-i', '--input', help='Input data as JSON string')
    run_parser.add_argument('--swarm', help='Specific swarm to run')
    
    # Visualize command
    visualize_parser = subparsers.add_parser('visualize', help='Visualize swarm topology')
    visualize_parser.add_argument('file', help='CORD file to visualize')
    visualize_parser.add_argument('--web', action='store_true',
                                 help='Generate web-based visualization')
    
    # Version command
    version_parser = subparsers.add_parser('version', help='Show version information')
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Handle version flag
    if args.version:
        return cmd_version(args)
    
    # Dispatch to command handlers
    if args.command == 'init':
        return cmd_init(args)
    elif args.command == 'compile':
        return cmd_compile(args)
    elif args.command == 'validate':
        return cmd_validate(args)
    elif args.command == 'run':
        return cmd_run(args)
    elif args.command == 'visualize':
        return cmd_visualize(args)
    elif args.command == 'version':
        return cmd_version(args)
    else:
        parser.print_help()
        return 0


if __name__ == '__main__':
    sys.exit(main())
