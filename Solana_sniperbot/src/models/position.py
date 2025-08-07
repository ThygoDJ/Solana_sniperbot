"""
Position Models - Dataclasses voor trading posities
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from enum import Enum


class PositionStatus(Enum):
    OPEN = "open"
    CLOSED = "closed"
    PENDING = "pending"
    FAILED = "failed"


class ExitReason(Enum):
    TAKE_PROFIT = "take_profit"
    STOP_LOSS = "stop_loss"
    TIME_LIMIT = "time_limit"
    MANUAL = "manual"
    EMERGENCY = "emergency"
    SECURITY_ALERT = "security_alert"


@dataclass
class Position:
    """Trading positie informatie"""
    
    # Basic position info
    token_address: str
    token_symbol: str
    status: PositionStatus = PositionStatus.OPEN
    
    # Entry details
    entry_price: float = 0.0
    entry_amount_sol: float = 0.0
    entry_time: datetime = None
    entry_transaction: Optional[str] = None
    
    # Current state
    current_price: float = 0.0
    current_value_sol: float = 0.0
    profit_percentage: float = 0.0
    
    # Exit details (filled when position closes)
    exit_price: Optional[float] = None
    exit_amount_sol: Optional[float] = None
    exit_time: Optional[datetime] = None
    exit_reason: Optional[ExitReason] = None
    exit_transaction: Optional[str] = None
    
    # Calculated fields
    realized_profit_loss: float = 0.0
    hold_time_seconds: float = 0.0
    is_active: bool = True
    
    # Metadata
    ai_confidence: float = 0.0
    security_score: float = 0.0
    notes: str = ""
    
    def __post_init__(self):
        if self.entry_time is None:
            self.entry_time = datetime.now()
        
        # Update derived fields
        self.update_current_state()
    
    def update_current_state(self):
        """Update current state van de positie"""
        if self.current_price > 0 and self.entry_price > 0:
            self.profit_percentage = ((self.current_price - self.entry_price) / self.entry_price) * 100
            self.current_value_sol = self.entry_amount_sol * (self.current_price / self.entry_price)
        
        if self.entry_time:
            self.hold_time_seconds = (datetime.now() - self.entry_time).total_seconds()
    
    def close_position(self, exit_price: float, exit_reason: ExitReason, exit_transaction: str = None):
        """Sluit de positie"""
        self.exit_price = exit_price
        self.exit_time = datetime.now()
        self.exit_reason = exit_reason
        self.exit_transaction = exit_transaction
        self.status = PositionStatus.CLOSED
        self.is_active = False
        
        # Calculate final P&L
        if self.entry_price > 0:
            self.exit_amount_sol = self.entry_amount_sol * (exit_price / self.entry_price)
            self.realized_profit_loss = self.exit_amount_sol - self.entry_amount_sol
        
        # Final hold time
        if self.entry_time:
            self.hold_time_seconds = (self.exit_time - self.entry_time).total_seconds()
    
    def get_hold_time_hours(self) -> float:
        """Verkrijg hold time in uren"""
        return self.hold_time_seconds / 3600
    
    def get_hold_time_formatted(self) -> str:
        """Verkrijg geformatteerde hold time"""
        hours = self.hold_time_seconds / 3600
        if hours < 1:
            minutes = self.hold_time_seconds / 60
            return f"{minutes:.1f}m"
        else:
            return f"{hours:.1f}h"
    
    def should_take_profit(self, take_profit_percentage: float) -> bool:
        """Controleer of take profit bereikt is"""
        return self.profit_percentage >= take_profit_percentage
    
    def should_stop_loss(self, stop_loss_percentage: float) -> bool:
        """Controleer of stop loss bereikt is"""
        return self.profit_percentage <= stop_loss_percentage
    
    def get_risk_reward_ratio(self) -> float:
        """Bereken risk/reward ratio van positie"""
        if self.exit_price and self.entry_price:
            if self.realized_profit_loss >= 0:
                return abs(self.realized_profit_loss) / self.entry_amount_sol
            else:
                return self.entry_amount_sol / abs(self.realized_profit_loss)
        return 1.0
    
    def to_dict(self) -> dict:
        """Convert naar dictionary voor export"""
        return {
            'token_address': self.token_address,
            'token_symbol': self.token_symbol,
            'status': self.status.value,
            'entry_price': self.entry_price,
            'entry_amount_sol': self.entry_amount_sol,
            'entry_time': self.entry_time.isoformat() if self.entry_time else None,
            'current_price': self.current_price,
            'profit_percentage': self.profit_percentage,
            'exit_price': self.exit_price,
            'exit_amount_sol': self.exit_amount_sol,
            'exit_time': self.exit_time.isoformat() if self.exit_time else None,
            'exit_reason': self.exit_reason.value if self.exit_reason else None,
            'realized_profit_loss': self.realized_profit_loss,
            'hold_time_hours': self.get_hold_time_hours(),
            'ai_confidence': self.ai_confidence,
            'security_score': self.security_score,
            'notes': self.notes
        }


@dataclass
class PaperTradingAccount:
    """Paper trading account staat"""
    
    # Account basics
    balance_sol: float = 10.0
    initial_balance: float = 10.0
    
    # Trading stats
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    
    # P&L tracking
    total_profit_loss: float = 0.0
    largest_win: float = 0.0
    largest_loss: float = 0.0
    
    # Positions
    positions: list = None
    
    # Account creation
    created_at: datetime = None
    
    def __post_init__(self):
        if self.positions is None:
            self.positions = []
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.initial_balance == 0:
            self.initial_balance = self.balance_sol
    
    def get_win_rate(self) -> float:
        """Bereken win rate percentage"""
        if self.total_trades == 0:
            return 0.0
        return (self.winning_trades / self.total_trades) * 100
    
    def get_total_return(self) -> float:
        """Bereken totaal return percentage"""
        if self.initial_balance == 0:
            return 0.0
        current_value = self.balance_sol + sum(pos.current_value_sol for pos in self.positions if pos.is_active)
        return ((current_value - self.initial_balance) / self.initial_balance) * 100
    
    def get_available_balance(self) -> float:
        """Bereken beschikbare balance (exclusief actieve posities)"""
        return self.balance_sol
    
    def get_invested_amount(self) -> float:
        """Bereken totaal geïnvesteerd bedrag in actieve posities"""
        return sum(pos.entry_amount_sol for pos in self.positions if pos.is_active)
    
    def get_portfolio_value(self) -> float:
        """Bereken totale portfolio waarde"""
        return self.balance_sol + sum(pos.current_value_sol for pos in self.positions if pos.is_active)
    
    def get_unrealized_pnl(self) -> float:
        """Bereken unrealized P&L van actieve posities"""
        return sum(pos.current_value_sol - pos.entry_amount_sol for pos in self.positions if pos.is_active)
    
    def add_trade(self, position: Position):
        """Voeg nieuwe trade toe"""
        self.positions.append(position)
        self.total_trades += 1
        
        # Update stats als positie gesloten is
        if not position.is_active:
            if position.realized_profit_loss > 0:
                self.winning_trades += 1
                self.largest_win = max(self.largest_win, position.realized_profit_loss)
            else:
                self.losing_trades += 1
                self.largest_loss = min(self.largest_loss, position.realized_profit_loss)
            
            self.total_profit_loss += position.realized_profit_loss
    
    def close_position(self, position: Position, exit_price: float, exit_reason: ExitReason):
        """Sluit een positie en update account"""
        position.close_position(exit_price, exit_reason)
        
        # Update account balance
        self.balance_sol += position.exit_amount_sol
        
        # Update statistics
        if position.realized_profit_loss > 0:
            self.winning_trades += 1
            self.largest_win = max(self.largest_win, position.realized_profit_loss)
        else:
            self.losing_trades += 1
            self.largest_loss = min(self.largest_loss, position.realized_profit_loss)
        
        self.total_profit_loss += position.realized_profit_loss
    
    def reset_account(self, new_balance: float = None):
        """Reset account naar initial state"""
        if new_balance is not None:
            self.balance_sol = new_balance
            self.initial_balance = new_balance
        else:
            self.balance_sol = self.initial_balance
        
        # Reset stats
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.total_profit_loss = 0.0
        self.largest_win = 0.0
        self.largest_loss = 0.0
        
        # Clear positions
        self.positions = []
        
        # Reset creation time
        self.created_at = datetime.now()
    
    def get_performance_summary(self) -> dict:
        """Verkrijg prestatie samenvatting"""
        return {
            'initial_balance': self.initial_balance,
            'current_balance': self.balance_sol,
            'portfolio_value': self.get_portfolio_value(),
            'total_return': self.get_total_return(),
            'total_trades': self.total_trades,
            'winning_trades': self.winning_trades,
            'losing_trades': self.losing_trades,
            'win_rate': self.get_win_rate(),
            'total_pnl': self.total_profit_loss,
            'largest_win': self.largest_win,
            'largest_loss': self.largest_loss,
            'active_positions': len([p for p in self.positions if p.is_active]),
            'invested_amount': self.get_invested_amount(),
            'unrealized_pnl': self.get_unrealized_pnl()
        }