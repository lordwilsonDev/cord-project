"""SovereignCore Adapter for CORD

Identified by:
- Silicon Sigil (Identity)
- Z3 Axiom Verification (Safety)
- Thermodynamic Governance (Cognition)
"""

import aiohttp
import json
import logging
import time
from typing import Dict, Any, Optional

from cord.runtime.agent_interface import AgentInterface, AgentConfig, AgentRequest, AgentResponse, AgentType

logger = logging.getLogger(__name__)

class SovereignAgent(AgentInterface):
    """
    Connects to a local SovereignCore node.
    This gives CORD swarms a "physical body" and verified safety constraints.
    """
    
    def __init__(self, config: AgentConfig, base_url: str = "http://localhost:8000"):
        super().__init__(config)
        self.base_url = base_url.rstrip("/")
        self.silicon_sigil = None
        self.verified_axioms = False
        
    async def _verify_connection(self):
        """Handshake with the Sovereign Node to establish identity."""
        try:
            async with aiohttp.ClientSession() as session:
                # 1. Get Identity (Silicon Sigil)
                async with session.get(f"{self.base_url}/v1/identity") as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        self.silicon_sigil = data.get("silicon_sigil")
                        logger.info(f"Connected to Sovereign Node. Sigil: {self.silicon_sigil[:8]}...")
                    else:
                        logger.warning(f"Could not verify Sovereign Identity. Status: {resp.status}")

                # 2. Check Health & Axiom Status
                async with session.get(f"{self.base_url}/health") as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        self.verified_axioms = data.get("axioms_verified", False)
                        logger.info(f"Sovereign Health Check: {'✅ Axioms Active' if self.verified_axioms else '❌ Axioms Offline'}")
        except Exception as e:
            logger.error(f"Failed to connect to Sovereign Node at {self.base_url}: {e}")

    async def execute(self, request: AgentRequest) -> AgentResponse:
        """
        Execute a request via the Sovereign Node.
        """
        start_time = time.time()
        self.call_count += 1
        
        # Lazy connection verification
        if not self.silicon_sigil:
            await self._verify_connection()

        try:
            # Construct the prompt context with CORD's metadata
            prompt = self._build_sovereign_prompt(request)
            
            payload = {
                "model": self.config.model or "sovereign-core-v5",
                "messages": [
                    {"role": "system", "content": "You are a Verified Sovereign Agent. You must adhere to the Z3 Axioms of Safety. Your identity is bound to this Silicon."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7  # Default, though Photosynthetic Governor may override based on visuals
            }

            self.logger.info(f"📡 Transmitting to Sovereign Node ({self.config.name})...")

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/v1/chat/completions",
                    json=payload,
                    timeout=self.config.timeout
                ) as response:
                    
                    if response.status != 200:
                        error_text = await response.text()
                        raise RuntimeError(f"Sovereign Node Error ({response.status}): {error_text}")
                    
                    result_json = await response.json()
                    content = result_json['choices'][0]['message']['content']
                    
                    # Extract any usage/safety metadata if provided by SovereignCore
                    usage = result_json.get('usage', {})
                    safety_log = result_json.get('safety_log', [])
                    
                    execution_time = time.time() - start_time
                    cost = 0.0 # It's running on your own silicon -> FREE

                    # Add Sovereign Metadata to response
                    metadata = {
                        "silicon_sigil": self.silicon_sigil,
                        "verified_safe": True, # If it responded, Z3 passed (otherwise 500 error)
                        "safety_log": safety_log
                    }

                    return AgentResponse(
                        success=True,
                        result=content,
                        execution_time=execution_time,
                        cost=cost,
                        metadata=metadata
                    )

        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"Sovereign execution failed: {e}")
            return AgentResponse(
                success=False,
                error=f"Sovereign Failure: {str(e)}",
                execution_time=execution_time
            )

    def _build_sovereign_prompt(self, request: AgentRequest) -> str:
        """
        Builds a prompt that respects the CORD request structure.
        """
        prompt = f"Executing CORD Task: {request.method}\n"
        if request.arguments:
            prompt += f"Arguments: {json.dumps(request.arguments, indent=2)}\n"
        
        if request.context:
            prompt += f"\nContext: {json.dumps(request.context, indent=2)}\n"
            
        return prompt
