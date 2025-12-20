"""Rate limiting and backpressure management."""

import time
import asyncio
from typing import Optional, Dict
from collections import deque
from dataclasses import dataclass


@dataclass
class RateLimitConfig:
    """Configuration for rate limiter."""
    max_requests: int = 100  # Maximum requests
    time_window: float = 60.0  # Time window in seconds
    burst_size: int = 10  # Maximum burst size
    

class RateLimiter:
    """Token bucket rate limiter."""
    
    def __init__(self, name: str, config: Optional[RateLimitConfig] = None):
        self.name = name
        self.config = config or RateLimitConfig()
        self.tokens = self.config.burst_size
        self.last_update = time.time()
        self.request_times: deque = deque()
        self.total_requests = 0
        self.total_throttled = 0
        
    def acquire(self, tokens: int = 1, block: bool = True, timeout: Optional[float] = None) -> bool:
        """Acquire tokens from the rate limiter.
        
        Args:
            tokens: Number of tokens to acquire
            block: Whether to block until tokens available
            timeout: Maximum time to wait (seconds)
            
        Returns:
            True if tokens acquired, False if rate limited
        """
        self.total_requests += 1
        start_time = time.time()
        
        while True:
            self._refill_tokens()
            
            if self.tokens >= tokens:
                self.tokens -= tokens
                self.request_times.append(time.time())
                return True
                
            if not block:
                self.total_throttled += 1
                return False
                
            if timeout and (time.time() - start_time) >= timeout:
                self.total_throttled += 1
                return False
                
            # Wait a bit before retrying
            time.sleep(0.1)
            
    async def acquire_async(self, tokens: int = 1, timeout: Optional[float] = None) -> bool:
        """Async version of acquire."""
        self.total_requests += 1
        start_time = time.time()
        
        while True:
            self._refill_tokens()
            
            if self.tokens >= tokens:
                self.tokens -= tokens
                self.request_times.append(time.time())
                return True
                
            if timeout and (time.time() - start_time) >= timeout:
                self.total_throttled += 1
                return False
                
            await asyncio.sleep(0.1)
            
    def _refill_tokens(self):
        """Refill tokens based on elapsed time."""
        now = time.time()
        elapsed = now - self.last_update
        
        # Calculate refill rate
        refill_rate = self.config.max_requests / self.config.time_window
        new_tokens = elapsed * refill_rate
        
        self.tokens = min(self.config.burst_size, self.tokens + new_tokens)
        self.last_update = now
        
        # Clean old request times
        cutoff = now - self.config.time_window
        while self.request_times and self.request_times[0] < cutoff:
            self.request_times.popleft()
            
    def get_current_rate(self) -> float:
        """Get current request rate (requests per second)."""
        self._refill_tokens()
        if not self.request_times:
            return 0.0
        time_span = time.time() - self.request_times[0]
        if time_span == 0:
            return 0.0
        return len(self.request_times) / time_span
        
    def get_stats(self) -> Dict:
        """Get rate limiter statistics."""
        return {
            "name": self.name,
            "total_requests": self.total_requests,
            "total_throttled": self.total_throttled,
            "throttle_rate": self.total_throttled / self.total_requests if self.total_requests > 0 else 0,
            "current_rate": self.get_current_rate(),
            "available_tokens": self.tokens,
            "max_rate": self.config.max_requests / self.config.time_window
        }
        
    def reset(self):
        """Reset the rate limiter."""
        self.tokens = self.config.burst_size
        self.last_update = time.time()
        self.request_times.clear()


class AdaptiveRateLimiter(RateLimiter):
    """Rate limiter that adapts based on success/failure rates."""
    
    def __init__(self, name: str, config: Optional[RateLimitConfig] = None):
        super().__init__(name, config)
        self.success_count = 0
        self.failure_count = 0
        self.adjustment_interval = 10.0  # Adjust every 10 seconds
        self.last_adjustment = time.time()
        self.min_rate = self.config.max_requests * 0.1
        self.max_rate = self.config.max_requests * 2.0
        
    def record_success(self):
        """Record a successful request."""
        self.success_count += 1
        self._maybe_adjust()
        
    def record_failure(self):
        """Record a failed request."""
        self.failure_count += 1
        self._maybe_adjust()
        
    def _maybe_adjust(self):
        """Adjust rate limit based on success/failure ratio."""
        now = time.time()
        if (now - self.last_adjustment) < self.adjustment_interval:
            return
            
        total = self.success_count + self.failure_count
        if total == 0:
            return
            
        success_rate = self.success_count / total
        
        # Adjust rate based on success rate
        if success_rate > 0.95:
            # High success rate, increase limit
            self.config.max_requests = min(self.max_rate, self.config.max_requests * 1.1)
        elif success_rate < 0.8:
            # Low success rate, decrease limit
            self.config.max_requests = max(self.min_rate, self.config.max_requests * 0.9)
            
        # Reset counters
        self.success_count = 0
        self.failure_count = 0
        self.last_adjustment = now
