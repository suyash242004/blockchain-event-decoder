"""
Event Signature Registry
Comprehensive database of DeFi protocol event signatures
"""

import logging
from typing import Dict, Any, Optional
import hashlib

logger = logging.getLogger(__name__)

class EventSignatureRegistry:
    """Registry of event signatures across DeFi protocols"""
    
    def __init__(self):
        self.event_signatures = self._build_signature_database()
    
    def _build_signature_database(self) -> Dict[str, Dict[str, Any]]:
        """Build comprehensive event signature database"""
        
        # Calculate keccak256 hash for event signatures
        def keccak256(text: str) -> str:
            import hashlib
            return '0x' + hashlib.sha3_256(text.encode()).hexdigest()[:64]
        
        signatures = {}
        
        # ERC-20 Standard Events
        transfer_sig = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
        signatures[transfer_sig] = {
            "name": "Transfer",
            "signature": "Transfer(address,address,uint256)",
            "inputs": [
                {"name": "from", "type": "address", "indexed": True},
                {"name": "to", "type": "address", "indexed": True},
                {"name": "value", "type": "uint256", "indexed": False}
            ],
            "protocols": ["ERC20", "Token"]
        }
        
        approval_sig = "0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925"
        signatures[approval_sig] = {
            "name": "Approval",
            "signature": "Approval(address,address,uint256)",
            "inputs": [
                {"name": "owner", "type": "address", "indexed": True},
                {"name": "spender", "type": "address", "indexed": True},
                {"name": "value", "type": "uint256", "indexed": False}
            ],
            "protocols": ["ERC20", "Token"]
        }
        
        # Bridge/Router Events
        bridge_sig = "0x58200b4c34ae05ee816d710053fff3fb75af4395915d3d2a771b24aa10e3cc5d"
        signatures[bridge_sig] = {
            "name": "BridgeRequest",
            "signature": "BridgeRequest(address,uint256,bytes)",
            "inputs": [
                {"name": "user", "type": "address", "indexed": True},
                {"name": "requestId", "type": "uint256", "indexed": True},
                {"name": "data", "type": "bytes", "indexed": False}
            ],
            "protocols": ["Bridge", "Router"]
        }
        
        deposit_sig = "0x1b2a7ff080b8cb6ff436ce0372e399692bbfb6d4ae5766fd8d58a7b8cc6142e6"
        signatures[deposit_sig] = {
            "name": "Deposit",
            "signature": "Deposit(address,address,uint256)",
            "inputs": [
                {"name": "user", "type": "address", "indexed": True},
                {"name": "token", "type": "address", "indexed": True},
                {"name": "amount", "type": "uint256", "indexed": False}
            ],
            "protocols": ["DeFi", "Curve", "Bridge"]
        }
        
        mint_approval_sig = "0xab8530f87dc9b59234c4623bf917212bb2536d647574c8e7e5da92c2ede0c9f8"
        signatures[mint_approval_sig] = {
            "name": "MintApproval", 
            "signature": "MintApproval(address,address,uint256)",
            "inputs": [
                {"name": "minter", "type": "address", "indexed": True},
                {"name": "recipient", "type": "address", "indexed": True},
                {"name": "amount", "type": "uint256", "indexed": False}
            ],
            "protocols": ["Token", "Minting"]
        }
        
        # Uniswap Events
        swap_sig = "0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822"
        signatures[swap_sig] = {
            "name": "Swap",
            "signature": "Swap(address,uint256,uint256,uint256,uint256,address)",
            "inputs": [
                {"name": "sender", "type": "address", "indexed": True},
                {"name": "amount0In", "type": "uint256", "indexed": False},
                {"name": "amount1In", "type": "uint256", "indexed": False},
                {"name": "amount0Out", "type": "uint256", "indexed": False},
                {"name": "amount1Out", "type": "uint256", "indexed": False},
                {"name": "to", "type": "address", "indexed": True}
            ],
            "protocols": ["Uniswap", "DEX"]
        }
        
        # Uniswap V3 Swap
        swap_v3_sig = "0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67"
        signatures[swap_v3_sig] = {
            "name": "Swap",
            "signature": "Swap(address,address,int256,int256,uint160,uint128,int24)",
            "inputs": [
                {"name": "sender", "type": "address", "indexed": True},
                {"name": "recipient", "type": "address", "indexed": True},
                {"name": "amount0", "type": "int256", "indexed": False},
                {"name": "amount1", "type": "int256", "indexed": False},
                {"name": "sqrtPriceX96", "type": "uint160", "indexed": False},
                {"name": "liquidity", "type": "uint128", "indexed": False},
                {"name": "tick", "type": "int24", "indexed": False}
            ],
            "protocols": ["Uniswap V3", "DEX"]
        }
        
        # Lending Protocol Events
        lending_deposit_sig = "0xde6857219544bb5b7746f48ed30be6386fefc61b2f864cacf559893bf50fd951"
        signatures[lending_deposit_sig] = {
            "name": "Deposit",
            "signature": "Deposit(address,address,uint256,address,uint16)",
            "inputs": [
                {"name": "reserve", "type": "address", "indexed": True},
                {"name": "user", "type": "address", "indexed": False},
                {"name": "onBehalfOf", "type": "address", "indexed": True},
                {"name": "amount", "type": "uint256", "indexed": False},
                {"name": "referralCode", "type": "uint16", "indexed": True}
            ],
            "protocols": ["Aave", "Lending"]
        }
        
        withdraw_sig = "0x3115d1449a7b732c986cba18244e897a450f61e1bb8d589cd2e69e6c8924f9f7"
        signatures[withdraw_sig] = {
            "name": "Withdraw",
            "signature": "Withdraw(address,address,address,uint256)",
            "inputs": [
                {"name": "reserve", "type": "address", "indexed": True},
                {"name": "user", "type": "address", "indexed": True},
                {"name": "to", "type": "address", "indexed": True},
                {"name": "amount", "type": "uint256", "indexed": False}
            ],
            "protocols": ["Aave", "Lending"]
        }
        
        # Staking Events  
        staking_deposit_sig = "0x90890809c654f11d6e72a28fa60149770a0d11ec6c92319d6ceb2bb0a4ea1a15"
        signatures[staking_deposit_sig] = {
            "name": "Deposited",
            "signature": "Deposited(address,uint256)",
            "inputs": [
                {"name": "user", "type": "address", "indexed": True},
                {"name": "amount", "type": "uint256", "indexed": False}
            ],
            "protocols": ["Lido", "Staking"]
        }
        
        # Pool Events
        mint_sig = "0x4c209b5fc8ad50758f13e2e1088ba56a560dff690a1c6fef26394f4c03821c4f"
        signatures[mint_sig] = {
            "name": "Mint",
            "signature": "Mint(address,uint256,uint256)",
            "inputs": [
                {"name": "sender", "type": "address", "indexed": True},
                {"name": "amount0", "type": "uint256", "indexed": False},
                {"name": "amount1", "type": "uint256", "indexed": False}
            ],
            "protocols": ["Uniswap", "Pool"]
        }
        
        burn_sig = "0xdccd412f0b1252819cb1fd330b93224ca42612892bb3f4f789976e6d81936496"
        signatures[burn_sig] = {
            "name": "Burn",
            "signature": "Burn(address,uint256,uint256,address)",
            "inputs": [
                {"name": "sender", "type": "address", "indexed": True},
                {"name": "amount0", "type": "uint256", "indexed": False},
                {"name": "amount1", "type": "uint256", "indexed": False},
                {"name": "to", "type": "address", "indexed": True}
            ],
            "protocols": ["Uniswap", "Pool"]
        }
        
        # Additional common events from the sample data
        unknown_sigs = [
            "0x458f5fa412d0f69b08dd84872b0215675cc67bc1d5b6fd93300a1c3878b86196",
            "0x7fcf532c15f0a6db0bd6d0e038bea71d30d808c7d98cb3bf7268a95bf5081b65",
            "0x2f8788117e7eff1d82e926ec794901d17c78024a50270940304540a733656f0d"
        ]
        
        for sig in unknown_sigs:
            signatures[sig] = {
                "name": "Unknown Event",
                "signature": "Unknown()",
                "inputs": [],
                "protocols": ["Unknown"]
            }
        
        logger.info(f"Built signature database with {len(signatures)} event signatures")
        return signatures
    
    def get_event_info(self, event_signature: str) -> Optional[Dict[str, Any]]:
        """Get event information from signature"""
        if event_signature in self.event_signatures:
            return self.event_signatures[event_signature]
        
        logger.debug(f"Unknown event signature: {event_signature}")
        return None
    
    def add_signature(self, signature: str, event_info: Dict[str, Any]) -> None:
        """Add new event signature to registry"""
        self.event_signatures[signature] = event_info
        logger.debug(f"Added new signature: {signature} -> {event_info['name']}")
    
    def get_all_signatures(self) -> Dict[str, Dict[str, Any]]:
        """Get all event signatures"""
        return self.event_signatures.copy()
    
    def get_signatures_by_protocol(self, protocol: str) -> Dict[str, Dict[str, Any]]:
        """Get event signatures for specific protocol"""
        result = {}
        for sig, info in self.event_signatures.items():
            if protocol.lower() in [p.lower() for p in info.get('protocols', [])]:
                result[sig] = info
        return result
    
    def get_signature_stats(self) -> Dict[str, Any]:
        """Get statistics about event signatures"""
        stats = {
            "total_signatures": len(self.event_signatures),
            "by_protocol": {},
            "event_names": {}
        }
        
        for info in self.event_signatures.values():
            event_name = info.get('name', 'Unknown')
            protocols = info.get('protocols', ['Unknown'])
            
            stats["event_names"][event_name] = stats["event_names"].get(event_name, 0) + 1
            
            for protocol in protocols:
                stats["by_protocol"][protocol] = stats["by_protocol"].get(protocol, 0) + 1
        
        return stats