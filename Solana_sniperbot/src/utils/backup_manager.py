"""
Backup Utilities - Data backup and export functions
Slaat trading data, posities en bot state op
"""

import csv
import json
import os
import logging
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

from models.position import Position


class BackupManager:
    """Manager voor alle backup operaties"""
    
    def __init__(self, backup_dir: str = "data/backups"):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)
        
    def create_timestamped_filename(self, base_name: str, extension: str = "json") -> str:
        """Maak timestamped bestandsnaam"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{base_name}_{timestamp}.{extension}"
    
    def save_to_json(self, data: Any, filename: str) -> bool:
        """Sla data op als JSON"""
        try:
            filepath = self.backup_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=self._json_serializer, ensure_ascii=False)
            
            self.logger.info(f"💾 Saved JSON backup: {filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save JSON backup {filename}: {e}")
            return False
    
    def save_to_csv(self, data: List[Dict], filename: str) -> bool:
        """Sla data op als CSV"""
        try:
            if not data:
                self.logger.warning(f"No data to save for {filename}")
                return False
            
            filepath = self.backup_dir / filename
            
            # Get all unique keys from all dictionaries
            all_keys = set()
            for item in data:
                all_keys.update(item.keys())
            
            fieldnames = sorted(list(all_keys))
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for item in data:
                    # Convert any complex objects to strings
                    row = {}
                    for key in fieldnames:
                        value = item.get(key, '')
                        if isinstance(value, (dict, list)):
                            row[key] = json.dumps(value)
                        elif isinstance(value, datetime):
                            row[key] = value.isoformat()
                        else:
                            row[key] = str(value) if value is not None else ''
                    writer.writerow(row)
            
            self.logger.info(f"💾 Saved CSV backup: {filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save CSV backup {filename}: {e}")
            return False
    
    def load_from_json(self, filename: str) -> Any:
        """Laad data van JSON"""
        try:
            filepath = self.backup_dir / filename
            
            if not filepath.exists():
                self.logger.warning(f"Backup file not found: {filepath}")
                return None
            
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.logger.info(f"📁 Loaded JSON backup: {filepath}")
            return data
            
        except Exception as e:
            self.logger.error(f"Failed to load JSON backup {filename}: {e}")
            return None
    
    def get_backup_files(self, pattern: str = "*") -> List[Path]:
        """Verkrijg lijst van backup bestanden"""
        try:
            return list(self.backup_dir.glob(pattern))
        except Exception as e:
            self.logger.error(f"Error listing backup files: {e}")
            return []
    
    def cleanup_old_backups(self, days_to_keep: int = 30):
        """Verwijder oude backup bestanden"""
        try:
            import time
            cutoff_time = time.time() - (days_to_keep * 24 * 3600)
            
            removed_count = 0
            for backup_file in self.backup_dir.iterdir():
                if backup_file.is_file() and backup_file.stat().st_mtime < cutoff_time:
                    backup_file.unlink()
                    removed_count += 1
            
            if removed_count > 0:
                self.logger.info(f"🧹 Cleaned up {removed_count} old backup files")
            
        except Exception as e:
            self.logger.error(f"Error cleaning up old backups: {e}")
    
    def _json_serializer(self, obj):
        """Custom JSON serializer voor complexe objecten"""
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif hasattr(obj, '__dict__'):
            return obj.__dict__
        elif hasattr(obj, '_asdict'):  # For namedtuples
            return obj._asdict()
        else:
            return str(obj)


# Global backup manager instance
backup_manager = BackupManager()


def save_positions_to_csv(positions: List[Position], filename: str = None) -> bool:
    """Sla posities op naar CSV bestand"""
    try:
        if not filename:
            filename = backup_manager.create_timestamped_filename("positions", "csv")
        
        # Convert positions to dictionaries
        positions_data = []
        for position in positions:
            pos_dict = {
                'token_address': position.token_address,
                'token_symbol': position.token_symbol,
                'entry_price': position.entry_price,
                'entry_amount_sol': position.entry_amount_sol,
                'entry_time': position.entry_time.isoformat() if position.entry_time else '',
                'current_price': position.current_price,
                'is_active': position.is_active,
                'exit_price': position.exit_price if position.exit_price else '',
                'exit_time': position.exit_time.isoformat() if position.exit_time else '',
                'profit_percentage': position.profit_percentage,
                'exit_reason': position.exit_reason,
                'profit_loss_sol': (position.entry_amount_sol * (position.current_price / position.entry_price) - position.entry_amount_sol) if position.entry_price > 0 else 0,
                'hold_time_hours': ((position.exit_time or datetime.now()) - position.entry_time).total_seconds() / 3600 if position.entry_time else 0,
            }
            positions_data.append(pos_dict)
        
        return backup_manager.save_to_csv(positions_data, filename)
        
    except Exception as e:
        logging.error(f"Error saving positions to CSV: {e}")
        return False


def save_trade_history_to_csv(trades: List[Position], filename: str = None) -> bool:
    """Sla trade geschiedenis op naar CSV"""
    try:
        if not filename:
            filename = backup_manager.create_timestamped_filename("trade_history", "csv")
        
        # Filter alleen afgesloten trades
        closed_trades = [trade for trade in trades if not trade.is_active]
        
        if not closed_trades:
            logging.info("No closed trades to save")
            return True
        
        # Convert to dictionaries with additional calculated fields
        trade_data = []
        for trade in closed_trades:
            profit_loss_sol = 0.0
            if trade.exit_price and trade.entry_price > 0:
                profit_loss_sol = trade.entry_amount_sol * (trade.exit_price / trade.entry_price) - trade.entry_amount_sol
            
            hold_time_hours = 0.0
            if trade.entry_time and trade.exit_time:
                hold_time_hours = (trade.exit_time - trade.entry_time).total_seconds() / 3600
            
            trade_dict = {
                'token_address': trade.token_address,
                'token_symbol': trade.token_symbol,
                'entry_time': trade.entry_time.isoformat() if trade.entry_time else '',
                'exit_time': trade.exit_time.isoformat() if trade.exit_time else '',
                'entry_price': trade.entry_price,
                'exit_price': trade.exit_price,
                'entry_amount_sol': trade.entry_amount_sol,
                'profit_percentage': trade.profit_percentage,
                'profit_loss_sol': profit_loss_sol,
                'exit_reason': trade.exit_reason,
                'hold_time_hours': hold_time_hours,
                'was_profitable': profit_loss_sol > 0,
            }
            trade_data.append(trade_dict)
        
        return backup_manager.save_to_csv(trade_data, filename)
        
    except Exception as e:
        logging.error(f"Error saving trade history to CSV: {e}")
        return False


def save_bot_state(state_dict: Dict, filename: str = None) -> bool:
    """Sla bot state op naar JSON"""
    try:
        if not filename:
            filename = backup_manager.create_timestamped_filename("bot_state", "json")
        
        # Add metadata
        enhanced_state = {
            'backup_metadata': {
                'created_at': datetime.now().isoformat(),
                'version': '1.0',
                'backup_type': 'bot_state',
            },
            'bot_state': state_dict,
        }
        
        return backup_manager.save_to_json(enhanced_state, filename)
        
    except Exception as e:
        logging.error(f"Error saving bot state: {e}")
        return False


def load_bot_state(filename: str) -> Dict:
    """Laad bot state van JSON"""
    try:
        data = backup_manager.load_from_json(filename)
        if data and 'bot_state' in data:
            return data['bot_state']
        return data or {}
        
    except Exception as e:
        logging.error(f"Error loading bot state: {e}")
        return {}


def export_trading_summary(positions: List[Position], filename: str = None) -> bool:
    """Exporteer trading samenvatting rapport"""
    try:
        if not filename:
            filename = backup_manager.create_timestamped_filename("trading_summary", "json")
        
        # Calculate summary statistics
        all_trades = [p for p in positions if not p.is_active]
        active_positions = [p for p in positions if p.is_active]
        
        if not all_trades and not active_positions:
            logging.info("No trading data to summarize")
            return True
        
        # Calculate metrics
        total_trades = len(all_trades)
        winning_trades = len([t for t in all_trades if t.profit_percentage > 0])
        losing_trades = len([t for t in all_trades if t.profit_percentage < 0])
        
        total_profit_loss = 0.0
        hold_times = []
        
        for trade in all_trades:
            if trade.exit_price and trade.entry_price > 0:
                profit_loss = trade.entry_amount_sol * (trade.exit_price / trade.entry_price) - trade.entry_amount_sol
                total_profit_loss += profit_loss
            
            if trade.entry_time and trade.exit_time:
                hold_time = (trade.exit_time - trade.entry_time).total_seconds() / 3600
                hold_times.append(hold_time)
        
        # Create summary
        summary = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'period_start': min([t.entry_time for t in all_trades if t.entry_time]).isoformat() if all_trades else None,
                'period_end': max([t.exit_time for t in all_trades if t.exit_time]).isoformat() if all_trades else None,
            },
            'overview': {
                'total_trades': total_trades,
                'active_positions': len(active_positions),
                'winning_trades': winning_trades,
                'losing_trades': losing_trades,
                'win_rate_percentage': (winning_trades / max(total_trades, 1)) * 100,
            },
            'financial': {
                'total_profit_loss_sol': total_profit_loss,
                'average_trade_size_sol': sum([t.entry_amount_sol for t in all_trades]) / max(total_trades, 1),
                'largest_win_percentage': max([t.profit_percentage for t in all_trades], default=0),
                'largest_loss_percentage': min([t.profit_percentage for t in all_trades], default=0),
            },
            'timing': {
                'average_hold_time_hours': sum(hold_times) / len(hold_times) if hold_times else 0,
                'shortest_hold_time_hours': min(hold_times) if hold_times else 0,
                'longest_hold_time_hours': max(hold_times) if hold_times else 0,
            },
            'exit_reasons': {},
        }
        
        # Count exit reasons
        for trade in all_trades:
            reason = trade.exit_reason or 'unknown'
            summary['exit_reasons'][reason] = summary['exit_reasons'].get(reason, 0) + 1
        
        return backup_manager.save_to_json(summary, filename)
        
    except Exception as e:
        logging.error(f"Error creating trading summary: {e}")
        return False


def create_full_backup(positions: List[Position], bot_state: Dict, ai_history: List[Dict] = None) -> bool:
    """Maak volledige backup van alle bot data"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        success_count = 0
        total_backups = 0
        
        # Save positions
        total_backups += 1
        if save_positions_to_csv(positions, f"full_backup_positions_{timestamp}.csv"):
            success_count += 1
        
        # Save trade history
        total_backups += 1
        if save_trade_history_to_csv(positions, f"full_backup_trades_{timestamp}.csv"):
            success_count += 1
        
        # Save bot state
        total_backups += 1
        if save_bot_state(bot_state, f"full_backup_state_{timestamp}.json"):
            success_count += 1
        
        # Save trading summary
        total_backups += 1
        if export_trading_summary(positions, f"full_backup_summary_{timestamp}.json"):
            success_count += 1
        
        # Save AI history if provided
        if ai_history:
            total_backups += 1
            ai_backup_data = {
                'metadata': {
                    'created_at': datetime.now().isoformat(),
                    'total_decisions': len(ai_history),
                },
                'decisions': ai_history,
            }
            if backup_manager.save_to_json(ai_backup_data, f"full_backup_ai_history_{timestamp}.json"):
                success_count += 1
        
        logging.info(f"📦 Full backup completed: {success_count}/{total_backups} files saved")
        return success_count == total_backups
        
    except Exception as e:
        logging.error(f"Error creating full backup: {e}")
        return False


def restore_from_backup(backup_date: str) -> Dict:
    """Herstel data van backup (gebaseerd op datum)"""
    try:
        restored_data = {
            'positions': [],
            'bot_state': {},
            'ai_history': [],
            'success': False,
        }
        
        # Look for backup files with the given date
        backup_files = backup_manager.get_backup_files(f"*{backup_date}*")
        
        if not backup_files:
            logging.warning(f"No backup files found for date: {backup_date}")
            return restored_data
        
        for backup_file in backup_files:
            filename = backup_file.name
            
            if 'state' in filename and filename.endswith('.json'):
                state_data = backup_manager.load_from_json(filename)
                if state_data:
                    restored_data['bot_state'] = state_data
            
            elif 'ai_history' in filename and filename.endswith('.json'):
                ai_data = backup_manager.load_from_json(filename)
                if ai_data and 'decisions' in ai_data:
                    restored_data['ai_history'] = ai_data['decisions']
        
        restored_data['success'] = True
        logging.info(f"📁 Backup restored from: {backup_date}")
        return restored_data
        
    except Exception as e:
        logging.error(f"Error restoring from backup: {e}")
        return {'success': False, 'error': str(e)}


def get_backup_statistics() -> Dict:
    """Verkrijg backup statistieken"""
    try:
        backup_files = backup_manager.get_backup_files()
        
        stats = {
            'total_backups': len(backup_files),
            'file_types': {},
            'oldest_backup': None,
            'newest_backup': None,
            'total_size_mb': 0.0,
        }
        
        if not backup_files:
            return stats
        
        import time
        
        oldest_time = float('inf')
        newest_time = 0.0
        total_size = 0
        
        for backup_file in backup_files:
            if backup_file.is_file():
                # File type counting
                suffix = backup_file.suffix
                stats['file_types'][suffix] = stats['file_types'].get(suffix, 0) + 1
                
                # Size calculation
                file_size = backup_file.stat().st_size
                total_size += file_size
                
                # Time tracking
                file_time = backup_file.stat().st_mtime
                if file_time < oldest_time:
                    oldest_time = file_time
                    stats['oldest_backup'] = backup_file.name
                
                if file_time > newest_time:
                    newest_time = file_time
                    stats['newest_backup'] = backup_file.name
        
        stats['total_size_mb'] = total_size / (1024 * 1024)
        
        if oldest_time != float('inf'):
            stats['oldest_backup_date'] = datetime.fromtimestamp(oldest_time).isoformat()
        if newest_time > 0:
            stats['newest_backup_date'] = datetime.fromtimestamp(newest_time).isoformat()
        
        return stats
        
    except Exception as e:
        logging.error(f"Error getting backup statistics: {e}")
        return {'error': str(e)}