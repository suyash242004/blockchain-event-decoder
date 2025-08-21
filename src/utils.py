"""
Utility functions for the blockchain event decoder
"""

import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, Optional

def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """Setup logging configuration"""
    
    # Create logs directory if it doesn't exist
    Path("logs").mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/decoder.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized at {log_level} level")
    
    return logger

def load_json_data(file_path: Path) -> Dict[str, Any]:
    """Load JSON data from file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        logging.getLogger(__name__).info(f"Loaded JSON data from {file_path}")
        return data
    except FileNotFoundError:
        logging.getLogger(__name__).error(f"File not found: {file_path}")
        raise
    except json.JSONDecodeError as e:
        logging.getLogger(__name__).error(f"Invalid JSON in {file_path}: {str(e)}")
        raise
    except Exception as e:
        logging.getLogger(__name__).error(f"Error loading {file_path}: {str(e)}")
        raise

def save_json_data(data: Dict[str, Any], file_path: Path) -> None:
    """Save data to JSON file"""
    try:
        # Create directory if it doesn't exist
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logging.getLogger(__name__).info(f"Saved JSON data to {file_path}")
    except Exception as e:
        logging.getLogger(__name__).error(f"Error saving to {file_path}: {str(e)}")
        raise

def format_address(address: str) -> str:
    """Format Ethereum address for display"""
    if not address:
        return "N/A"
    
    if address == "0x0000000000000000000000000000000000000000":
        return "0x0000..."
    
    if len(address) >= 42:
        return f"{address[:6]}...{address[-4:]}"
    
    return address

def format_hash(hash_str: str) -> str:
    """Format transaction hash for display"""
    if not hash_str or len(hash_str) < 10:
        return hash_str
    
    return f"{hash_str[:10]}...{hash_str[-8:]}"

def wei_to_ether(wei_amount: str, decimals: int = 18) -> float:
    """Convert Wei amount to Ether"""
    try:
        wei = int(wei_amount) if wei_amount else 0
        return wei / (10 ** decimals)
    except (ValueError, TypeError):
        return 0.0

def format_amount(amount: str, symbol: str = "", decimals: int = 18) -> str:
    """Format token amount for display"""
    try:
        amount_float = wei_to_ether(amount, decimals)
        
        if amount_float == 0:
            return "0"
        elif amount_float < 0.001:
            formatted = f"{amount_float:.8f}"
        elif amount_float < 1:
            formatted = f"{amount_float:.4f}"
        else:
            formatted = f"{amount_float:.3f}"
        
        return f"{formatted} {symbol}".strip()
    except:
        return f"{amount} {symbol}".strip()

def is_contract_address(address: str) -> bool:
    """Check if address looks like a contract address"""
    if not address or len(address) != 42:
        return False
    
    if not address.startswith('0x'):
        return False
    
    # Basic check - not a zero address and has proper format
    try:
        int(address, 16)
        return address != "0x0000000000000000000000000000000000000000"
    except ValueError:
        return False

def validate_log_structure(log: Dict[str, Any]) -> bool:
    """Validate that log has required structure"""
    required_fields = ['address', 'topics', 'data', 'blockNumber', 'transactionHash']
    
    for field in required_fields:
        if field not in log:
            return False
    
    # Validate topics is a list
    if not isinstance(log.get('topics'), list):
        return False
    
    # Validate at least one topic (event signature)
    if len(log.get('topics', [])) == 0:
        return False
    
    return True

def get_token_decimals(token_address: str) -> int:
    """Get common token decimals"""
    decimals_map = {
        '0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48': 6,   # USDC
        '0xdac17f958d2ee523a2206206994597c13d831ec7': 6,   # USDT
        '0x6b175474e89094c44da98b954eedeac495271d0f': 18,  # DAI
        '0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2': 18,  # WETH
        '0x2260fac5e5542a773aa44fbcfedf7c193bc2c599': 8,   # WBTC
        '0x7d1afa7b718fb893db30a3abc0cfc608aacfebb0': 18,  # MATIC
        '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913': 6,   # USDC.e
    }
    
    return decimals_map.get(token_address.lower(), 18)

def calculate_processing_stats(start_time: float, end_time: float, total_logs: int) -> Dict[str, Any]:
    """Calculate processing statistics"""
    processing_time = end_time - start_time
    rate = total_logs / processing_time if processing_time > 0 else 0
    
    return {
        "processing_time": processing_time,
        "total_logs": total_logs,
        "processing_rate": f"{rate:.2f} logs/second",
        "average_time_per_log": f"{(processing_time / total_logs * 1000):.2f}ms" if total_logs > 0 else "0ms"
    }

def create_error_log_entry(log: Dict[str, Any], error: Exception) -> Dict[str, Any]:
    """Create error log entry for failed processing"""
    return {
        "transactionHash": log.get('transactionHash', 'unknown'),
        "blockNumber": log.get('blockNumber', 0),
        "logIndex": log.get('logIndex', 0),
        "contractAddress": log.get('address', 'unknown'),
        "error": str(error),
        "error_type": type(error).__name__,
        "raw_log": log
    }

def validate_ethereum_address(address: str) -> bool:
    """Validate Ethereum address format"""
    if not isinstance(address, str):
        return False
    
    if not address.startswith('0x'):
        return False
    
    if len(address) != 42:
        return False
    
    try:
        int(address[2:], 16)
        return True
    except ValueError:
        return False

def clean_hex_string(hex_str: str) -> str:
    """Clean and validate hex string"""
    if not hex_str:
        return "0x"
    
    if not hex_str.startswith('0x'):
        hex_str = '0x' + hex_str
    
    try:
        # Validate it's proper hex
        int(hex_str, 16)
        return hex_str
    except ValueError:
        return "0x"

class PerformanceTimer:
    """Simple performance timer context manager"""
    
    def __init__(self, name: str):
        self.name = name
        self.start_time = None
        self.logger = logging.getLogger(__name__)
    
    def __enter__(self):
        import time
        self.start_time = time.time()
        self.logger.debug(f"Starting {self.name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        import time
        duration = time.time() - self.start_time
        self.logger.info(f"Completed {self.name} in {duration:.3f}s")

def get_event_signature_hash(event_signature: str) -> str:
    """Generate keccak256 hash for event signature"""
    import hashlib
    
    # Remove any existing 0x prefix
    if event_signature.startswith('0x'):
        event_signature = event_signature[2:]
    
    # Calculate Keccak-256 hash
    keccak = hashlib.sha3_256()
    keccak.update(event_signature.encode('utf-8'))
    
    return '0x' + keccak.hexdigest()[:64]

def batch_process(items: list, batch_size: int = 100):
    """Process items in batches"""
    for i in range(0, len(items), batch_size):
        yield items[i:i + batch_size]