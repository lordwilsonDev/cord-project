"""Auction Protocol

Implements auction mechanisms for task allocation among agents.
"""

import asyncio
from typing import List, Any, Dict, Optional
from dataclasses import dataclass
from .base import Protocol, ProtocolConfig, ProtocolMessage, ProtocolType


@dataclass
class Bid:
    """Represents a bid in an auction"""
    bidder: str
    amount: float
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class AuctionProtocol(Protocol):
    """Auction protocol for task allocation"""
    
    def __init__(self, config: ProtocolConfig):
        super().__init__(config)
        
        # Extract rules
        self.mechanism = config.rules.get('mechanism', 'sealed_bid')  # sealed_bid, open_bid, vickrey
        self.min_bid = config.rules.get('min_bid', 0.0)
        self.max_bid = config.rules.get('max_bid', float('inf'))
        self.reserve_price = config.rules.get('reserve_price', 0.0)
    
    async def execute(self, participants: List[Any], initial_data: Any) -> Any:
        """
        Execute an auction among participants
        
        Args:
            participants: List of agent participants (bidders)
            initial_data: Dictionary with 'task' description
            
        Returns:
            The auction result with winner and winning bid
        """
        self.state.participants = [p.config.name for p in participants]
        
        task = initial_data.get('task', 'Task to be allocated')
        
        self.logger.info(f"Starting {self.mechanism} auction for: {task}")
        
        if self.mechanism == 'sealed_bid':
            result = await self._sealed_bid_auction(participants, task)
        elif self.mechanism == 'open_bid':
            result = await self._open_bid_auction(participants, task)
        elif self.mechanism == 'vickrey':
            result = await self._vickrey_auction(participants, task)
        else:
            raise ValueError(f"Unknown auction mechanism: {self.mechanism}")
        
        self.state.result = result
        self.state.is_complete = True
        
        return result
    
    async def _sealed_bid_auction(self, participants: List[Any], task: str) -> Dict[str, Any]:
        """Sealed-bid auction (first-price)"""
        bids = []
        
        # Collect sealed bids
        for participant in participants:
            try:
                bid_amount = await participant.call('bid',
                    task=task,
                    min_bid=self.min_bid,
                    max_bid=self.max_bid
                )
                
                # Validate bid
                if not self._is_valid_bid(bid_amount):
                    self.logger.warning(f"Invalid bid from {participant.config.name}: {bid_amount}")
                    continue
                
                bid = Bid(bidder=participant.config.name, amount=float(bid_amount))
                bids.append(bid)
                
                # Record the bid
                message = ProtocolMessage(
                    sender=participant.config.name,
                    receiver=None,
                    content=bid_amount,
                    message_type="bid"
                )
                self.add_message(message)
            
            except Exception as e:
                self.logger.error(f"Error getting bid from {participant.config.name}: {e}")
        
        # Determine winner (highest bid)
        if not bids:
            return {
                'winner': None,
                'winning_bid': None,
                'reason': 'No valid bids received'
            }
        
        winning_bid = max(bids, key=lambda b: b.amount)
        
        # Check reserve price
        if winning_bid.amount < self.reserve_price:
            return {
                'winner': None,
                'winning_bid': None,
                'reason': f'No bid met reserve price of {self.reserve_price}',
                'highest_bid': winning_bid.amount
            }
        
        return {
            'winner': winning_bid.bidder,
            'winning_bid': winning_bid.amount,
            'mechanism': 'sealed_bid',
            'all_bids': [{'bidder': b.bidder, 'amount': b.amount} for b in bids]
        }
    
    async def _open_bid_auction(self, participants: List[Any], task: str) -> Dict[str, Any]:
        """Open-bid auction (English auction)"""
        current_bid = self.min_bid
        current_winner = None
        bid_history = []
        
        max_rounds = 10  # Prevent infinite loops
        
        for round_num in range(max_rounds):
            self.state.round = round_num + 1
            new_bids = False
            
            # Each participant can bid
            for participant in participants:
                try:
                    bid_amount = await participant.call('bid',
                        task=task,
                        current_bid=current_bid,
                        current_winner=current_winner
                    )
                    
                    # Check if bid is higher than current
                    if bid_amount and float(bid_amount) > current_bid:
                        if self._is_valid_bid(bid_amount):
                            current_bid = float(bid_amount)
                            current_winner = participant.config.name
                            new_bids = True
                            
                            bid_history.append({
                                'round': round_num + 1,
                                'bidder': participant.config.name,
                                'amount': current_bid
                            })
                            
                            self.logger.info(f"New bid: {participant.config.name} - ${current_bid}")
                
                except Exception as e:
                    self.logger.error(f"Error getting bid from {participant.config.name}: {e}")
            
            # If no new bids, auction ends
            if not new_bids:
                break
        
        if current_winner and current_bid >= self.reserve_price:
            return {
                'winner': current_winner,
                'winning_bid': current_bid,
                'mechanism': 'open_bid',
                'rounds': self.state.round,
                'bid_history': bid_history
            }
        else:
            return {
                'winner': None,
                'winning_bid': None,
                'reason': 'No valid bids or reserve price not met'
            }
    
    async def _vickrey_auction(self, participants: List[Any], task: str) -> Dict[str, Any]:
        """Vickrey auction (second-price sealed-bid)"""
        # Collect sealed bids (same as sealed-bid)
        bids = []
        
        for participant in participants:
            try:
                bid_amount = await participant.call('bid',
                    task=task,
                    min_bid=self.min_bid,
                    max_bid=self.max_bid
                )
                
                if self._is_valid_bid(bid_amount):
                    bid = Bid(bidder=participant.config.name, amount=float(bid_amount))
                    bids.append(bid)
            
            except Exception as e:
                self.logger.error(f"Error getting bid from {participant.config.name}: {e}")
        
        if len(bids) < 2:
            return {
                'winner': None,
                'winning_bid': None,
                'reason': 'Not enough bids for Vickrey auction (need at least 2)'
            }
        
        # Sort bids by amount (descending)
        sorted_bids = sorted(bids, key=lambda b: b.amount, reverse=True)
        
        # Winner is highest bidder, but pays second-highest price
        winner = sorted_bids[0]
        second_price = sorted_bids[1].amount
        
        # Check reserve price
        if winner.amount < self.reserve_price:
            return {
                'winner': None,
                'winning_bid': None,
                'reason': f'Highest bid did not meet reserve price of {self.reserve_price}'
            }
        
        return {
            'winner': winner.bidder,
            'winning_bid': second_price,  # Pay second price!
            'highest_bid': winner.amount,
            'mechanism': 'vickrey',
            'all_bids': [{'bidder': b.bidder, 'amount': b.amount} for b in bids]
        }
    
    def _is_valid_bid(self, bid_amount: Any) -> bool:
        """Validate a bid amount"""
        try:
            amount = float(bid_amount)
            return self.min_bid <= amount <= self.max_bid
        except (TypeError, ValueError):
            return False


if __name__ == "__main__":
    print("Auction protocol loaded successfully")
