"""CORD State Manager

Manages persistent state for swarm executions.
Implements the "Virtual Meeting Room" concept.
"""

import json
import pickle
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from datetime import datetime
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class StateSnapshot:
    """A snapshot of swarm state at a point in time"""
    execution_id: str
    swarm_name: str
    timestamp: datetime
    memory: Dict[str, Any]
    iteration: int
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'StateSnapshot':
        """Create from dictionary"""
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


@dataclass
class ExecutionHistory:
    """History of a swarm execution"""
    execution_id: str
    swarm_name: str
    start_time: datetime
    end_time: Optional[datetime]
    status: str  # "running", "completed", "failed"
    snapshots: List[StateSnapshot]
    final_result: Any = None
    error: Optional[str] = None


class StateManager:
    """Manages state persistence for CORD swarms"""
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize the state manager
        
        Args:
            storage_path: Path to store state files. If None, uses in-memory storage.
        """
        self.storage_path = Path(storage_path) if storage_path else None
        self.in_memory_state: Dict[str, ExecutionHistory] = {}
        
        if self.storage_path:
            self.storage_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"State manager initialized with storage at {self.storage_path}")
        else:
            logger.info("State manager initialized with in-memory storage")
    
    def create_execution(self, execution_id: str, swarm_name: str) -> ExecutionHistory:
        """Create a new execution history"""
        history = ExecutionHistory(
            execution_id=execution_id,
            swarm_name=swarm_name,
            start_time=datetime.now(),
            end_time=None,
            status="running",
            snapshots=[]
        )
        
        self.in_memory_state[execution_id] = history
        self._persist_history(history)
        
        logger.info(f"Created execution {execution_id} for swarm {swarm_name}")
        return history
    
    def save_snapshot(self, execution_id: str, memory: Dict[str, Any], 
                     iteration: int, metadata: Optional[Dict[str, Any]] = None) -> StateSnapshot:
        """Save a state snapshot"""
        history = self.in_memory_state.get(execution_id)
        if not history:
            raise ValueError(f"Execution {execution_id} not found")
        
        snapshot = StateSnapshot(
            execution_id=execution_id,
            swarm_name=history.swarm_name,
            timestamp=datetime.now(),
            memory=memory.copy(),
            iteration=iteration,
            metadata=metadata or {}
        )
        
        history.snapshots.append(snapshot)
        self._persist_history(history)
        
        logger.debug(f"Saved snapshot for execution {execution_id} at iteration {iteration}")
        return snapshot
    
    def complete_execution(self, execution_id: str, result: Any):
        """Mark an execution as completed"""
        history = self.in_memory_state.get(execution_id)
        if not history:
            raise ValueError(f"Execution {execution_id} not found")
        
        history.end_time = datetime.now()
        history.status = "completed"
        history.final_result = result
        
        self._persist_history(history)
        logger.info(f"Execution {execution_id} completed successfully")
    
    def fail_execution(self, execution_id: str, error: str):
        """Mark an execution as failed"""
        history = self.in_memory_state.get(execution_id)
        if not history:
            raise ValueError(f"Execution {execution_id} not found")
        
        history.end_time = datetime.now()
        history.status = "failed"
        history.error = error
        
        self._persist_history(history)
        logger.error(f"Execution {execution_id} failed: {error}")
    
    def get_execution(self, execution_id: str) -> Optional[ExecutionHistory]:
        """Get execution history"""
        # Try in-memory first
        if execution_id in self.in_memory_state:
            return self.in_memory_state[execution_id]
        
        # Try loading from disk
        if self.storage_path:
            return self._load_history(execution_id)
        
        return None
    
    def get_latest_snapshot(self, execution_id: str) -> Optional[StateSnapshot]:
        """Get the latest state snapshot for an execution"""
        history = self.get_execution(execution_id)
        if history and history.snapshots:
            return history.snapshots[-1]
        return None
    
    def restore_from_snapshot(self, execution_id: str, snapshot_index: int = -1) -> Dict[str, Any]:
        """Restore memory state from a snapshot"""
        history = self.get_execution(execution_id)
        if not history:
            raise ValueError(f"Execution {execution_id} not found")
        
        if not history.snapshots:
            raise ValueError(f"No snapshots found for execution {execution_id}")
        
        snapshot = history.snapshots[snapshot_index]
        logger.info(f"Restored state from snapshot at iteration {snapshot.iteration}")
        return snapshot.memory.copy()
    
    def list_executions(self, swarm_name: Optional[str] = None) -> List[ExecutionHistory]:
        """List all executions, optionally filtered by swarm name"""
        executions = list(self.in_memory_state.values())
        
        if swarm_name:
            executions = [e for e in executions if e.swarm_name == swarm_name]
        
        return executions
    
    def _persist_history(self, history: ExecutionHistory):
        """Persist execution history to disk"""
        if not self.storage_path:
            return
        
        file_path = self.storage_path / f"{history.execution_id}.json"
        
        try:
            data = {
                'execution_id': history.execution_id,
                'swarm_name': history.swarm_name,
                'start_time': history.start_time.isoformat(),
                'end_time': history.end_time.isoformat() if history.end_time else None,
                'status': history.status,
                'snapshots': [s.to_dict() for s in history.snapshots],
                'final_result': history.final_result,
                'error': history.error
            }
            
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2)
        
        except Exception as e:
            logger.error(f"Failed to persist history: {e}")
    
    def _load_history(self, execution_id: str) -> Optional[ExecutionHistory]:
        """Load execution history from disk"""
        if not self.storage_path:
            return None
        
        file_path = self.storage_path / f"{execution_id}.json"
        
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            history = ExecutionHistory(
                execution_id=data['execution_id'],
                swarm_name=data['swarm_name'],
                start_time=datetime.fromisoformat(data['start_time']),
                end_time=datetime.fromisoformat(data['end_time']) if data['end_time'] else None,
                status=data['status'],
                snapshots=[StateSnapshot.from_dict(s) for s in data['snapshots']],
                final_result=data.get('final_result'),
                error=data.get('error')
            )
            
            self.in_memory_state[execution_id] = history
            return history
        
        except Exception as e:
            logger.error(f"Failed to load history: {e}")
            return None
    
    def cleanup_old_executions(self, days: int = 30):
        """Clean up executions older than specified days"""
        if not self.storage_path:
            return
        
        cutoff_date = datetime.now() - timedelta(days=days)
        removed_count = 0
        
        for file_path in self.storage_path.glob("*.json"):
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                
                start_time = datetime.fromisoformat(data['start_time'])
                if start_time < cutoff_date:
                    file_path.unlink()
                    removed_count += 1
                    
                    # Remove from in-memory cache
                    execution_id = data['execution_id']
                    if execution_id in self.in_memory_state:
                        del self.in_memory_state[execution_id]
            
            except Exception as e:
                logger.error(f"Failed to process {file_path}: {e}")
        
        logger.info(f"Cleaned up {removed_count} old executions")


if __name__ == "__main__":
    # Test the state manager
    from datetime import timedelta
    
    manager = StateManager()
    
    # Create an execution
    history = manager.create_execution("test-123", "test_swarm")
    
    # Save some snapshots
    manager.save_snapshot("test-123", {"input": "hello", "output": None}, 0)
    manager.save_snapshot("test-123", {"input": "hello", "output": "world"}, 1)
    
    # Complete the execution
    manager.complete_execution("test-123", "final result")
    
    # Retrieve the execution
    retrieved = manager.get_execution("test-123")
    print(f"Retrieved execution: {retrieved.execution_id}, status: {retrieved.status}")
    print(f"Snapshots: {len(retrieved.snapshots)}")
