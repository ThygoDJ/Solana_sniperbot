"""
Position Management System
Handles individual position tracking and management
"""

import asyncio
import logging
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, List, Optional, Any
from dataclasses import asdict

from models.position import Position, PositionStatus
from models.config import BotConfig


class PositionManager:
    """
    Manages individual trading positions
    
    Features:
    - Position lifecycle tracking
    - P&L calculations
    - Risk management
    - Automated exit conditions
    """
    
    def __init__(self, config: BotConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Position storage
        self.positions: Dict[str, Position] = {}
        
        # Tracking metrics
        self.total_positions_opened = 0
        self.total_positions_closed = 0
        
        # Risk management
        self.position_size_limits = {
            'max_position_size_sol': Decimal(str(config.investment_amount_sol * 2)),  # 2x normal size max
            'min_position_size_sol': Decimal(str(config.investment_amount_sol * 0.1))  # 0.1x normal size min
        }
        
    def add_position(self, position: Position) -> bool:
        """
        Add a new position to management
        
        Args:
            position: Position to add
            
        Returns:
            True if added successfully, False otherwise
        """
        try:
            if position.token_address in self.positions:
                self.logger.warning(f"Position for {position.token_symbol} already exists")
                return False
            
            # Validate position
            if not self._validate_position(position):
                return False
            
            # Add position
            self.positions[position.token_address] = position
            self.total_positions_opened += 1
            
            self.logger.info(f"📊 Position added: {position.token_symbol}")
            self.logger.info(f"   Entry Price: {position.entry_price}")
            self.logger.info(f"   Amount: {position.amount_tokens} tokens")
            self.logger.info(f"   Investment: {position.amount_sol_invested} SOL")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error adding position: {e}")
            return False
    
    def update_position_price(self, token_address: str, current_price: float) -> bool:
        """
        Update current price for a position
        
        Args:
            token_address: Token contract address
            current_price: Current market price
            
        Returns:
            True if updated successfully
        """
        try:
            position = self.positions.get(token_address)
            if not position or position.status != PositionStatus.OPEN:
                return False
            
            # Update current price
            position.current_price = current_price
            
            # Calculate P&L
            price_change = (current_price - float(position.entry_price)) / float(position.entry_price)
            position.profit_percentage = price_change * 100
            
            # Calculate SOL P&L
            current_value = current_price * float(position.amount_tokens)
            position.pnl_sol = Decimal(str(current_value)) - position.amount_sol_invested
            
            # Update last price update time
            position.last_price_update = datetime.now()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating position price: {e}")
            return False
    
    def close_position(self, token_address: str, exit_price: float, reason: str = "Manual") -> bool:
        """
        Close a position
        
        Args:
            token_address: Token contract address
            exit_price: Final exit price
            reason: Reason for closing
            
        Returns:
            True if closed successfully
        """
        try:
            position = self.positions.get(token_address)
            if not position:
                self.logger.warning(f"Position not found for closing: {token_address}")
                return False
            
            if position.status != PositionStatus.OPEN:
                self.logger.warning(f"Position {position.token_symbol} is not open")
                return False
            
            # Update exit information
            position.exit_price = Decimal(str(exit_price))
            position.exit_time = datetime.now()
            position.status = PositionStatus.CLOSED
            position.exit_reason = reason
            
            # Calculate final P&L
            price_change = (exit_price - float(position.entry_price)) / float(position.entry_price)
            position.profit_percentage = price_change * 100
            
            exit_value = exit_price * float(position.amount_tokens)
            position.pnl_sol = Decimal(str(exit_value)) - position.amount_sol_invested
            
            # Calculate hold time
            hold_time = position.exit_time - position.entry_time
            position.hold_time_minutes = hold_time.total_seconds() / 60
            
            self.total_positions_closed += 1
            
            self.logger.info(f"📊 Position closed: {position.token_symbol}")
            self.logger.info(f"   Exit Price: {exit_price}")
            self.logger.info(f"   P&L: {position.pnl_sol:+.4f} SOL ({position.profit_percentage:+.1f}%)")
            self.logger.info(f"   Hold Time: {position.hold_time_minutes:.1f} minutes")
            self.logger.info(f"   Reason: {reason}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error closing position: {e}")
            return False
    
    def get_position(self, token_address: str) -> Optional[Position]:
        """Get position by token address"""
        return self.positions.get(token_address)
    
    def get_open_positions(self) -> List[Position]:
        """Get all open positions"""
        return [pos for pos in self.positions.values() if pos.status == PositionStatus.OPEN]
    
    def get_closed_positions(self) -> List[Position]:
        """Get all closed positions"""
        return [pos for pos in self.positions.values() if pos.status == PositionStatus.CLOSED]
    
    def get_positions_by_status(self, status: PositionStatus) -> List[Position]:
        """Get positions by status"""
        return [pos for pos in self.positions.values() if pos.status == status]
    
    def get_position_count(self) -> Dict[str, int]:
        """Get position counts by status"""
        return {
            'total': len(self.positions),
            'open': len(self.get_open_positions()),
            'closed': len(self.get_closed_positions()),
            'failed': len(self.get_positions_by_status(PositionStatus.FAILED))
        }
    
    def get_positions_needing_exit(self) -> List[Position]:
        """
        Get positions that need to be exited based on conditions
        
        Returns:
            List of positions that should be closed
        """
        positions_to_exit = []
        
        for position in self.get_open_positions():
            exit_reason = self._check_exit_conditions(position)
            if exit_reason:
                positions_to_exit.append((position, exit_reason))
        
        return positions_to_exit
    
    def _check_exit_conditions(self, position: Position) -> Optional[str]:
        """
        Check if position meets exit conditions
        
        Args:
            position: Position to check
            
        Returns:
            Exit reason if should exit, None otherwise
        """
        try:
            # Check if we have current price
            if position.current_price is None:
                return None
            
            # Take profit check
            if position.profit_percentage >= self.config.take_profit_percentage:
                return f"Take Profit (+{position.profit_percentage:.1f}%)"
            
            # Stop loss check
            if position.profit_percentage <= self.config.stop_loss_percentage:
                return f"Stop Loss ({position.profit_percentage:.1f}%)"
            
            # Time-based exit (if configured)
            if hasattr(self.config, 'max_hold_time_minutes') and self.config.max_hold_time_minutes:
                hold_time_minutes = (datetime.now() - position.entry_time).total_seconds() / 60
                if hold_time_minutes >= self.config.max_hold_time_minutes:
                    return f"Max Hold Time ({hold_time_minutes:.1f} minutes)"
            
            # Stale price check (price hasn't updated in too long)
            if position.last_price_update:
                time_since_update = (datetime.now() - position.last_price_update).total_seconds() / 60
                if time_since_update >= 30:  # 30 minutes without price update
                    return f"Stale Price ({time_since_update:.1f} minutes)"
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error checking exit conditions: {e}")
            return None
    
    def _validate_position(self, position: Position) -> bool:
        """Validate position before adding"""
        try:
            # Check required fields
            if not position.token_address or not position.token_symbol:
                self.logger.error("Position missing required fields")
                return False
            
            # Check position size limits
            if position.amount_sol_invested > self.position_size_limits['max_position_size_sol']:
                self.logger.error(f"Position size too large: {position.amount_sol_invested} SOL")
                return False
            
            if position.amount_sol_invested < self.position_size_limits['min_position_size_sol']:
                self.logger.error(f"Position size too small: {position.amount_sol_invested} SOL")
                return False
            
            # Check that amounts are positive
            if position.amount_sol_invested <= 0 or position.amount_tokens <= 0:
                self.logger.error("Position amounts must be positive")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating position: {e}")
            return False
    
    def calculate_portfolio_metrics(self) -> Dict[str, Any]:
        """Calculate comprehensive portfolio metrics"""
        try:
            open_positions = self.get_open_positions()
            closed_positions = self.get_closed_positions()
            
            # Basic counts
            total_positions = len(self.positions)
            
            # Investment totals
            total_invested = sum(pos.amount_sol_invested for pos in self.positions.values())
            open_invested = sum(pos.amount_sol_invested for pos in open_positions)
            
            # P&L calculations
            realized_pnl = sum(pos.pnl_sol for pos in closed_positions if pos.pnl_sol)
            unrealized_pnl = sum(pos.pnl_sol for pos in open_positions if pos.pnl_sol)
            total_pnl = realized_pnl + unrealized_pnl
            
            # Win/Loss statistics
            profitable_positions = [pos for pos in closed_positions if pos.pnl_sol and pos.pnl_sol > 0]
            losing_positions = [pos for pos in closed_positions if pos.pnl_sol and pos.pnl_sol <= 0]
            
            win_rate = (len(profitable_positions) / len(closed_positions) * 100) if closed_positions else 0
            
            # Average metrics
            avg_hold_time = sum(pos.hold_time_minutes for pos in closed_positions if pos.hold_time_minutes) / len(closed_positions) if closed_positions else 0
            avg_profit_pct = sum(pos.profit_percentage for pos in profitable_positions) / len(profitable_positions) if profitable_positions else 0
            avg_loss_pct = sum(pos.profit_percentage for pos in losing_positions) / len(losing_positions) if losing_positions else 0
            
            # Risk metrics
            max_drawdown = self._calculate_max_drawdown(closed_positions)
            
            return {
                'total_positions': total_positions,
                'open_positions': len(open_positions),
                'closed_positions': len(closed_positions),
                'total_invested_sol': float(total_invested),
                'open_invested_sol': float(open_invested),
                'realized_pnl_sol': float(realized_pnl),
                'unrealized_pnl_sol': float(unrealized_pnl),
                'total_pnl_sol': float(total_pnl),
                'win_rate_pct': win_rate,
                'profitable_positions': len(profitable_positions),
                'losing_positions': len(losing_positions),
                'avg_hold_time_minutes': avg_hold_time,
                'avg_profit_pct': avg_profit_pct,
                'avg_loss_pct': avg_loss_pct,
                'max_drawdown_pct': max_drawdown,
                'roi_pct': (float(total_pnl) / float(total_invested) * 100) if total_invested > 0 else 0
            }
            
        except Exception as e:
            self.logger.error(f"Error calculating portfolio metrics: {e}")
            return {}
    
    def _calculate_max_drawdown(self, positions: List[Position]) -> float:
        """Calculate maximum drawdown from closed positions"""
        if not positions:
            return 0.0
        
        # Sort by exit time
        sorted_positions = sorted(positions, key=lambda p: p.exit_time or datetime.min)
        
        # Calculate running P&L
        running_pnl = 0.0
        peak_pnl = 0.0
        max_drawdown = 0.0
        
        for position in sorted_positions:
            if position.pnl_sol:
                running_pnl += float(position.pnl_sol)
                peak_pnl = max(peak_pnl, running_pnl)
                drawdown = (peak_pnl - running_pnl) / peak_pnl * 100 if peak_pnl > 0 else 0
                max_drawdown = max(max_drawdown, drawdown)
        
        return max_drawdown
    
    def get_top_performers(self, limit: int = 5) -> List[Position]:
        """Get top performing closed positions"""
        closed_positions = self.get_closed_positions()
        
        # Sort by profit percentage descending
        sorted_positions = sorted(
            closed_positions,
            key=lambda p: p.profit_percentage or 0,
            reverse=True
        )
        
        return sorted_positions[:limit]
    
    def get_worst_performers(self, limit: int = 5) -> List[Position]:
        """Get worst performing closed positions"""
        closed_positions = self.get_closed_positions()
        
        # Sort by profit percentage ascending
        sorted_positions = sorted(
            closed_positions,
            key=lambda p: p.profit_percentage or 0
        )
        
        return sorted_positions[:limit]
    
    def get_positions_summary(self) -> Dict[str, Any]:
        """Get summary of all positions for display"""
        try:
            metrics = self.calculate_portfolio_metrics()
            top_performers = self.get_top_performers(3)
            worst_performers = self.get_worst_performers(3)
            
            return {
                'metrics': metrics,
                'open_positions': [self._position_to_dict(pos) for pos in self.get_open_positions()],
                'top_performers': [self._position_to_dict(pos) for pos in top_performers],
                'worst_performers': [self._position_to_dict(pos) for pos in worst_performers],
                'recent_closes': [self._position_to_dict(pos) for pos in self.get_closed_positions()[-5:]]
            }
            
        except Exception as e:
            self.logger.error(f"Error getting positions summary: {e}")
            return {}
    
    def _position_to_dict(self, position: Position) -> Dict[str, Any]:
        """Convert position to dictionary for serialization"""
        try:
            pos_dict = asdict(position)
            
            # Convert Decimal to float for JSON serialization
            for key, value in pos_dict.items():
                if isinstance(value, Decimal):
                    pos_dict[key] = float(value)
                elif isinstance(value, datetime):
                    pos_dict[key] = value.isoformat()
            
            return pos_dict
            
        except Exception as e:
            self.logger.error(f"Error converting position to dict: {e}")
            return {}
    
    def export_positions_to_csv(self, filename: str = None) -> str:
        """Export all positions to CSV file"""
        try:
            import csv
            from pathlib import Path
            
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"positions_export_{timestamp}.csv"
            
            filepath = Path("data/exports") / filename
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'token_address', 'token_symbol', 'token_name', 'status',
                    'entry_time', 'exit_time', 'entry_price', 'exit_price', 'current_price',
                    'amount_tokens', 'amount_sol_invested', 'pnl_sol', 'profit_percentage',
                    'hold_time_minutes', 'exit_reason', 'ai_confidence', 'ai_reason'
                ]
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for position in self.positions.values():
                    row = self._position_to_dict(position)
                    # Only include fields that exist in fieldnames
                    filtered_row = {k: v for k, v in row.items() if k in fieldnames}
                    writer.writerow(filtered_row)
            
            self.logger.info(f"📁 Positions exported to: {filepath}")
            return str(filepath)
            
        except Exception as e:
            self.logger.error(f"Error exporting positions to CSV: {e}")
            return ""
    
    def cleanup_old_positions(self, days_old: int = 30):
        """Remove closed positions older than specified days"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days_old)
            positions_to_remove = []
            
            for token_address, position in self.positions.items():
                if (position.status == PositionStatus.CLOSED and 
                    position.exit_time and 
                    position.exit_time < cutoff_date):
                    positions_to_remove.append(token_address)
            
            for token_address in positions_to_remove:
                del self.positions[token_address]
            
            if positions_to_remove:
                self.logger.info(f"🧹 Cleaned up {len(positions_to_remove)} old positions")
            
        except Exception as e:
            self.logger.error(f"Error cleaning up old positions: {e}")
    
    async def monitor_positions(self, price_fetcher_func):
        """
        Monitor all open positions and update prices
        
        Args:
            price_fetcher_func: Async function to fetch current prices
        """
        open_positions = self.get_open_positions()
        
        if not open_positions:
            return
        
        self.logger.debug(f"Monitoring {len(open_positions)} open positions")
        
        for position in open_positions:
            try:
                # Fetch current price
                current_price = await price_fetcher_func(position.token_address)
                
                if current_price:
                    self.update_position_price(position.token_address, current_price)
                else:
                    self.logger.warning(f"Could not fetch price for {position.token_symbol}")
                
            except Exception as e:
                self.logger.error(f"Error monitoring position {position.token_symbol}: {e}")
            
            # Small delay between price fetches
            await asyncio.sleep(0.1)
    
    def get_risk_metrics(self) -> Dict[str, Any]:
        """Calculate risk metrics for the portfolio"""
        try:
            open_positions = self.get_open_positions()
            
            # Total exposure
            total_exposure = sum(pos.amount_sol_invested for pos in open_positions)
            
            # Concentration risk (largest position as % of total)
            if open_positions:
                largest_position = max(pos.amount_sol_invested for pos in open_positions)
                concentration_pct = float(largest_position / total_exposure * 100) if total_exposure > 0 else 0
            else:
                concentration_pct = 0
            
            # Unrealized loss exposure
            positions_at_loss = [pos for pos in open_positions if pos.profit_percentage and pos.profit_percentage < 0]
            total_unrealized_loss = sum(pos.pnl_sol for pos in positions_at_loss if pos.pnl_sol)
            
            # Average position age
            if open_positions:
                avg_age_minutes = sum(
                    (datetime.now() - pos.entry_time).total_seconds() / 60 
                    for pos in open_positions
                ) / len(open_positions)
            else:
                avg_age_minutes = 0
            
            return {
                'total_exposure_sol': float(total_exposure),
                'position_count': len(open_positions),
                'concentration_risk_pct': concentration_pct,
                'positions_at_loss': len(positions_at_loss),
                'total_unrealized_loss_sol': float(total_unrealized_loss),
                'avg_position_age_minutes': avg_age_minutes,
                'risk_level': self._assess_risk_level(concentration_pct, len(positions_at_loss), len(open_positions))
            }
            
        except Exception as e:
            self.logger.error(f"Error calculating risk metrics: {e}")
            return {}
    
    def _assess_risk_level(self, concentration_pct: float, positions_at_loss: int, total_positions: int) -> str:
        """Assess overall risk level"""
        risk_score = 0
        
        # Concentration risk
        if concentration_pct > 50:
            risk_score += 3
        elif concentration_pct > 30:
            risk_score += 2
        elif concentration_pct > 20:
            risk_score += 1
        
        # Losing positions ratio
        if total_positions > 0:
            loss_ratio = positions_at_loss / total_positions
            if loss_ratio > 0.7:
                risk_score += 3
            elif loss_ratio > 0.5:
                risk_score += 2
            elif loss_ratio > 0.3:
                risk_score += 1
        
        # Too many positions
        if total_positions > 10:
            risk_score += 2
        elif total_positions > 7:
            risk_score += 1
        
        # Assess level
        if risk_score >= 6:
            return "HIGH"
        elif risk_score >= 3:
            return "MEDIUM"
        else:
            return "LOW"


class PositionAnalyzer:
    """
    Advanced position analysis and insights
    """
    
    def __init__(self, position_manager: PositionManager):
        self.position_manager = position_manager
        self.logger = logging.getLogger(f"{__name__}.Analyzer")
    
    def analyze_performance_patterns(self) -> Dict[str, Any]:
        """Analyze patterns in position performance"""
        try:
            closed_positions = self.position_manager.get_closed_positions()
            
            if not closed_positions:
                return {'message': 'No closed positions to analyze'}
            
            # Time-based analysis
            time_analysis = self._analyze_by_time_periods(closed_positions)
            
            # Hold time analysis
            hold_time_analysis = self._analyze_by_hold_time(closed_positions)
            
            # Entry price analysis
            entry_price_analysis = self._analyze_by_entry_price(closed_positions)
            
            return {
                'time_periods': time_analysis,
                'hold_times': hold_time_analysis,
                'entry_prices': entry_price_analysis,
                'recommendations': self._generate_recommendations(closed_positions)
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing performance patterns: {e}")
            return {}
    
    def _analyze_by_time_periods(self, positions: List[Position]) -> Dict[str, Any]:
        """Analyze performance by time periods (hour of day, day of week)"""
        import calendar
        from collections import defaultdict
        
        hourly_performance = defaultdict(list)
        daily_performance = defaultdict(list)
        
        for pos in positions:
            if pos.entry_time and pos.profit_percentage is not None:
                hour = pos.entry_time.hour
                day = calendar.day_name[pos.entry_time.weekday()]
                
                hourly_performance[hour].append(pos.profit_percentage)
                daily_performance[day].append(pos.profit_percentage)
        
        # Calculate averages
        hourly_avg = {hour: sum(perfs)/len(perfs) for hour, perfs in hourly_performance.items()}
        daily_avg = {day: sum(perfs)/len(perfs) for day, perfs in daily_performance.items()}
        
        return {
            'best_hours': sorted(hourly_avg.items(), key=lambda x: x[1], reverse=True)[:3],
            'worst_hours': sorted(hourly_avg.items(), key=lambda x: x[1])[:3],
            'best_days': sorted(daily_avg.items(), key=lambda x: x[1], reverse=True)[:3],
            'worst_days': sorted(daily_avg.items(), key=lambda x: x[1])[:3]
        }
    
    def _analyze_by_hold_time(self, positions: List[Position]) -> Dict[str, Any]:
        """Analyze performance by hold time"""
        short_term = []  # < 30 minutes
        medium_term = []  # 30 minutes - 4 hours
        long_term = []  # > 4 hours
        
        for pos in positions:
            if pos.hold_time_minutes and pos.profit_percentage is not None:
                if pos.hold_time_minutes < 30:
                    short_term.append(pos.profit_percentage)
                elif pos.hold_time_minutes < 240:  # 4 hours
                    medium_term.append(pos.profit_percentage)
                else:
                    long_term.append(pos.profit_percentage)
        
        def calc_stats(data):
            if not data:
                return {'count': 0, 'avg': 0, 'win_rate': 0}
            return {
                'count': len(data),
                'avg': sum(data) / len(data),
                'win_rate': len([x for x in data if x > 0]) / len(data) * 100
            }
        
        return {
            'short_term': calc_stats(short_term),
            'medium_term': calc_stats(medium_term),
            'long_term': calc_stats(long_term)
        }
    
    def _analyze_by_entry_price(self, positions: List[Position]) -> Dict[str, Any]:
        """Analyze performance by entry price ranges"""
        very_low = []   # < 0.000001
        low = []        # 0.000001 - 0.00001
        medium = []     # 0.00001 - 0.0001
        high = []       # > 0.0001
        
        for pos in positions:
            if pos.entry_price and pos.profit_percentage is not None:
                price = float(pos.entry_price)
                if price < 0.000001:
                    very_low.append(pos.profit_percentage)
                elif price < 0.00001:
                    low.append(pos.profit_percentage)
                elif price < 0.0001:
                    medium.append(pos.profit_percentage)
                else:
                    high.append(pos.profit_percentage)
        
        def calc_stats(data, label):
            if not data:
                return {'label': label, 'count': 0, 'avg': 0, 'win_rate': 0}
            return {
                'label': label,
                'count': len(data),
                'avg': sum(data) / len(data),
                'win_rate': len([x for x in data if x > 0]) / len(data) * 100
            }
        
        return {
            'very_low_price': calc_stats(very_low, '< 0.000001'),
            'low_price': calc_stats(low, '0.000001 - 0.00001'),
            'medium_price': calc_stats(medium, '0.00001 - 0.0001'),
            'high_price': calc_stats(high, '> 0.0001')
        }
    
    def _generate_recommendations(self, positions: List[Position]) -> List[str]:
        """Generate trading recommendations based on analysis"""
        recommendations = []
        
        if not positions:
            return ["Not enough data for recommendations"]
        
        # Win rate analysis
        winning_positions = [p for p in positions if p.profit_percentage and p.profit_percentage > 0]
        win_rate = len(winning_positions) / len(positions) * 100
        
        if win_rate < 40:
            recommendations.append("🔴 Low win rate detected. Consider tightening entry criteria or improving token selection.")
        elif win_rate > 60:
            recommendations.append("🟢 Good win rate. Current strategy is working well.")
        
        # Hold time analysis
        avg_hold_time = sum(p.hold_time_minutes for p in positions if p.hold_time_minutes) / len(positions)
        
        if avg_hold_time > 240:  # > 4 hours
            recommendations.append("⏰ Positions held for long periods. Consider taking profits earlier.")
        elif avg_hold_time < 15:  # < 15 minutes
            recommendations.append("⚡ Very short hold times. May be exiting too quickly.")
        
        # P&L analysis
        avg_pnl = sum(float(p.pnl_sol) for p in positions if p.pnl_sol) / len(positions)
        
        if avg_pnl < 0:
            recommendations.append("📉 Average P&L is negative. Review risk management and exit strategies.")
        
        return recommendations