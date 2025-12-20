"""AI-powered swarm optimization and auto-tuning."""

import time
import random
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
import json


@dataclass
class SwarmMetrics:
    """Metrics for swarm performance."""
    total_executions: int = 0
    successful_executions: int = 0
    failed_executions: int = 0
    average_duration: float = 0.0
    average_cost: float = 0.0
    agent_utilization: Dict[str, float] = field(default_factory=dict)
    bottlenecks: List[str] = field(default_factory=list)
    
    @property
    def success_rate(self) -> float:
        if self.total_executions == 0:
            return 0.0
        return self.successful_executions / self.total_executions


@dataclass
class OptimizationSuggestion:
    """A suggested optimization."""
    type: str  # "parallelization", "caching", "timeout", "retry", "model_swap"
    target: str  # Agent or swarm component
    description: str
    expected_improvement: float  # Percentage improvement
    confidence: float  # 0-1
    implementation: str  # How to implement
    

class SwarmOptimizer:
    """Analyzes and optimizes swarm performance."""
    
    def __init__(self):
        self.execution_history: List[Dict[str, Any]] = []
        self.agent_performance: Dict[str, List[float]] = {}
        self.optimization_history: List[OptimizationSuggestion] = []
        
    def record_execution(self, swarm_name: str, duration: float, cost: float, 
                        success: bool, agent_timings: Dict[str, float]):
        """Record a swarm execution for analysis.
        
        Args:
            swarm_name: Name of the swarm
            duration: Total execution time
            cost: Total cost
            success: Whether execution succeeded
            agent_timings: Dict of agent_id -> execution_time
        """
        self.execution_history.append({
            "timestamp": time.time(),
            "swarm_name": swarm_name,
            "duration": duration,
            "cost": cost,
            "success": success,
            "agent_timings": agent_timings
        })
        
        # Update agent performance history
        for agent_id, timing in agent_timings.items():
            if agent_id not in self.agent_performance:
                self.agent_performance[agent_id] = []
            self.agent_performance[agent_id].append(timing)
            
    def analyze_performance(self, swarm_name: str) -> SwarmMetrics:
        """Analyze performance metrics for a swarm.
        
        Args:
            swarm_name: Name of the swarm to analyze
            
        Returns:
            SwarmMetrics object
        """
        executions = [e for e in self.execution_history if e["swarm_name"] == swarm_name]
        
        if not executions:
            return SwarmMetrics()
            
        metrics = SwarmMetrics(
            total_executions=len(executions),
            successful_executions=sum(1 for e in executions if e["success"]),
            failed_executions=sum(1 for e in executions if not e["success"]),
            average_duration=sum(e["duration"] for e in executions) / len(executions),
            average_cost=sum(e["cost"] for e in executions) / len(executions)
        )
        
        # Calculate agent utilization
        all_agents = set()
        for e in executions:
            all_agents.update(e["agent_timings"].keys())
            
        for agent_id in all_agents:
            timings = [e["agent_timings"].get(agent_id, 0) for e in executions]
            avg_timing = sum(timings) / len(timings)
            metrics.agent_utilization[agent_id] = avg_timing
            
        # Identify bottlenecks (agents taking >50% of total time)
        for agent_id, timing in metrics.agent_utilization.items():
            if timing > metrics.average_duration * 0.5:
                metrics.bottlenecks.append(agent_id)
                
        return metrics
        
    def suggest_optimizations(self, swarm_name: str) -> List[OptimizationSuggestion]:
        """Generate optimization suggestions for a swarm.
        
        Args:
            swarm_name: Name of the swarm
            
        Returns:
            List of optimization suggestions
        """
        metrics = self.analyze_performance(swarm_name)
        suggestions = []
        
        # Suggestion 1: Parallelize independent agents
        if len(metrics.agent_utilization) > 1:
            suggestions.append(OptimizationSuggestion(
                type="parallelization",
                target=swarm_name,
                description="Execute independent agents in parallel to reduce total duration",
                expected_improvement=30.0,
                confidence=0.8,
                implementation="Use 'parallel' block in CORD flow definition"
            ))
            
        # Suggestion 2: Optimize bottleneck agents
        for bottleneck in metrics.bottlenecks:
            suggestions.append(OptimizationSuggestion(
                type="model_swap",
                target=bottleneck,
                description=f"Agent '{bottleneck}' is a bottleneck. Consider using a faster model.",
                expected_improvement=40.0,
                confidence=0.7,
                implementation=f"Change model from 'gpt-4' to 'gpt-4-turbo' or 'gpt-3.5-turbo'"
            ))
            
        # Suggestion 3: Add caching for repeated operations
        if metrics.total_executions > 10:
            suggestions.append(OptimizationSuggestion(
                type="caching",
                target=swarm_name,
                description="Add caching for frequently repeated agent calls",
                expected_improvement=50.0,
                confidence=0.6,
                implementation="Enable response caching in agent configuration"
            ))
            
        # Suggestion 4: Adjust timeouts if success rate is low
        if metrics.success_rate < 0.8:
            suggestions.append(OptimizationSuggestion(
                type="timeout",
                target=swarm_name,
                description="Low success rate detected. Consider increasing timeouts.",
                expected_improvement=20.0,
                confidence=0.9,
                implementation="Increase timeout values in agent constraints"
            ))
            
        # Suggestion 5: Optimize retry strategy
        if metrics.success_rate < 0.9 and metrics.success_rate > 0.5:
            suggestions.append(OptimizationSuggestion(
                type="retry",
                target=swarm_name,
                description="Moderate failure rate. Implement exponential backoff retry.",
                expected_improvement=15.0,
                confidence=0.85,
                implementation="Add retry_policy with exponential backoff"
            ))
            
        self.optimization_history.extend(suggestions)
        return suggestions
        
    def auto_tune_timeouts(self, agent_id: str) -> float:
        """Automatically tune timeout for an agent based on historical performance.
        
        Args:
            agent_id: Agent to tune
            
        Returns:
            Recommended timeout in seconds
        """
        if agent_id not in self.agent_performance:
            return 30.0  # Default
            
        timings = self.agent_performance[agent_id]
        if not timings:
            return 30.0
            
        # Use 95th percentile + 20% buffer
        sorted_timings = sorted(timings)
        p95_index = int(len(sorted_timings) * 0.95)
        p95_timing = sorted_timings[p95_index] if p95_index < len(sorted_timings) else sorted_timings[-1]
        
        recommended_timeout = p95_timing * 1.2
        return max(10.0, recommended_timeout)  # Minimum 10 seconds
        
    def detect_anomalies(self, swarm_name: str) -> List[Dict[str, Any]]:
        """Detect anomalous behavior in swarm executions.
        
        Args:
            swarm_name: Name of the swarm
            
        Returns:
            List of detected anomalies
        """
        executions = [e for e in self.execution_history if e["swarm_name"] == swarm_name]
        
        if len(executions) < 10:
            return []  # Need more data
            
        anomalies = []
        
        # Calculate baseline metrics
        durations = [e["duration"] for e in executions]
        costs = [e["cost"] for e in executions]
        
        avg_duration = sum(durations) / len(durations)
        avg_cost = sum(costs) / len(costs)
        
        # Detect outliers (>2x average)
        for i, execution in enumerate(executions[-10:]):  # Check last 10
            if execution["duration"] > avg_duration * 2:
                anomalies.append({
                    "type": "slow_execution",
                    "timestamp": execution["timestamp"],
                    "description": f"Execution took {execution['duration']:.2f}s (avg: {avg_duration:.2f}s)",
                    "severity": "warning"
                })
                
            if execution["cost"] > avg_cost * 2:
                anomalies.append({
                    "type": "high_cost",
                    "timestamp": execution["timestamp"],
                    "description": f"Execution cost ${execution['cost']:.2f} (avg: ${avg_cost:.2f})",
                    "severity": "warning"
                })
                
        # Detect sudden failure spikes
        recent_failures = sum(1 for e in executions[-5:] if not e["success"])
        if recent_failures >= 3:
            anomalies.append({
                "type": "failure_spike",
                "timestamp": time.time(),
                "description": f"{recent_failures} failures in last 5 executions",
                "severity": "critical"
            })
            
        return anomalies
        
    def predict_execution_time(self, swarm_name: str) -> Tuple[float, float]:
        """Predict execution time for next run.
        
        Args:
            swarm_name: Name of the swarm
            
        Returns:
            Tuple of (predicted_time, confidence)
        """
        executions = [e for e in self.execution_history if e["swarm_name"] == swarm_name]
        
        if len(executions) < 3:
            return (30.0, 0.3)  # Low confidence default
            
        # Simple moving average with recent bias
        recent_durations = [e["duration"] for e in executions[-10:]]
        predicted_time = sum(recent_durations) / len(recent_durations)
        
        # Calculate confidence based on variance
        variance = sum((d - predicted_time) ** 2 for d in recent_durations) / len(recent_durations)
        std_dev = variance ** 0.5
        
        # Lower confidence if high variance
        confidence = max(0.5, 1.0 - (std_dev / predicted_time))
        
        return (predicted_time, confidence)
        
    def export_report(self, swarm_name: str) -> str:
        """Generate optimization report.
        
        Args:
            swarm_name: Name of the swarm
            
        Returns:
            Markdown-formatted report
        """
        metrics = self.analyze_performance(swarm_name)
        suggestions = self.suggest_optimizations(swarm_name)
        anomalies = self.detect_anomalies(swarm_name)
        predicted_time, confidence = self.predict_execution_time(swarm_name)
        
        report = f"""# Swarm Optimization Report: {swarm_name}

## Performance Metrics

- **Total Executions**: {metrics.total_executions}
- **Success Rate**: {metrics.success_rate * 100:.1f}%
- **Average Duration**: {metrics.average_duration:.2f}s
- **Average Cost**: ${metrics.average_cost:.4f}
- **Predicted Next Execution**: {predicted_time:.2f}s (confidence: {confidence * 100:.0f}%)

## Agent Utilization

"""
        
        for agent_id, timing in sorted(metrics.agent_utilization.items(), key=lambda x: x[1], reverse=True):
            percentage = (timing / metrics.average_duration * 100) if metrics.average_duration > 0 else 0
            report += f"- **{agent_id}**: {timing:.2f}s ({percentage:.1f}% of total)\n"
            
        if metrics.bottlenecks:
            report += f"\n### ⚠️ Bottlenecks Detected\n\n"
            for bottleneck in metrics.bottlenecks:
                report += f"- {bottleneck}\n"
                
        report += f"\n## Optimization Suggestions\n\n"
        
        for i, suggestion in enumerate(suggestions, 1):
            report += f"""### {i}. {suggestion.type.title()}

**Target**: {suggestion.target}  
**Description**: {suggestion.description}  
**Expected Improvement**: {suggestion.expected_improvement:.0f}%  
**Confidence**: {suggestion.confidence * 100:.0f}%  
**Implementation**: {suggestion.implementation}

"""
        
        if anomalies:
            report += f"\n## 🚨 Anomalies Detected\n\n"
            for anomaly in anomalies:
                report += f"- **[{anomaly['severity'].upper()}]** {anomaly['type']}: {anomaly['description']}\n"
                
        return report
