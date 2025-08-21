"""
Protocol Identifier Module
Identifies DeFi protocols from contract addresses
"""

import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class ProtocolInfo:
    name: str
    protocol_type: str
    version: Optional[str] = None
    description: Optional[str] = None

class ProtocolIdentifier:
    """Identifies protocols from contract addresses"""
    
    def __init__(self):
        self.protocol_mapping = self._build_protocol_mapping()
        self.token_mapping = self._build_token_mapping()
    
    def _build_protocol_mapping(self) -> Dict[str, ProtocolInfo]:
        """Build comprehensive protocol mapping"""
        return {
            # Lending Protocols
            "0x7d2768de32b0b80b7a3454c06bdac94a69ddc7a9": ProtocolInfo("Aave", "lending", "v2", "Aave V2 LendingPool"),
            "0x87870bca3f3fd6335c3f4ce8392d69350b4fa4e2": ProtocolInfo("Aave", "lending", "v3", "Aave V3 Pool"),
            "0x3d9819210a31b4961b30ef54be2aed79b9c9cd3b": ProtocolInfo("Compound", "lending", "v2", "Compound V2 Comptroller"),
            "0xc3d688b66703497daa19211eedff47f25384cdc3": ProtocolInfo("Compound", "lending", "v3", "Compound V3 Comet"),
            
            # DEX Protocols
            "0x1f9840a85d5af5bf1d1762f925bdaddc4201f984": ProtocolInfo("Uniswap", "dex", "v3", "Uniswap V3 Router"),
            "0xe592427a0aece92de3edee1f18e0157c05861564": ProtocolInfo("Uniswap", "dex", "v3", "Uniswap V3 SwapRouter"),
            "0x68b3465833fb72a70ecdf485e0e4c7bd8665fc45": ProtocolInfo("Uniswap", "dex", "v3", "Uniswap V3 SwapRouter02"),
            "0x7a250d5630b4cf539739df2c5dacb4c659f2488d": ProtocolInfo("Uniswap", "dex", "v2", "Uniswap V2 Router"),
            "0xd9e1ce17f2641f24ae83637ab66a2cca9c378b9f": ProtocolInfo("SushiSwap", "dex", "v1", "SushiSwap Router"),
            "0x1b02da8cb0d097eb8d57a175b88c7d8b47997506": ProtocolInfo("SushiSwap", "dex", "v2", "SushiSwap Router V2"),
            
            # Bridge/Router Protocols  
            "0x0a992d191deec32afe36203ad87d7d289a738f81": ProtocolInfo("Curve Bridge", "bridge", "v1", "Curve Cross-Chain Bridge"),
            "0xf2614a233c7c3e7f08b1f887ba133a13f1eb2c55": ProtocolInfo("Socket", "bridge", "v1", "Socket Bridge Router"),
            "0xbd3fa81b58ba92a82136038b25adec7066af3155": ProtocolInfo("Curve", "dex", "v1", "Curve Pool"),
            
            # System/Native Contracts
            "0x0000000000000000000000000000000000001010": ProtocolInfo("Polygon", "system", "native", "Polygon Native Token"),
            
            # Staking Protocols
            "0xae7ab96520de3a18e5e111b5eaab095312d7fe84": ProtocolInfo("Lido", "staking", "v1", "Lido stETH"),
            "0x16de59092dae5ccf4a1e6439d611fd0653f0bd01": ProtocolInfo("RocketPool", "staking", "v1", "Rocket Pool ETH"),
            
            # Known Token Contracts
            "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48": ProtocolInfo("USDC", "token", "erc20", "USD Coin"),
            "0xdac17f958d2ee523a2206206994597c13d831ec7": ProtocolInfo("USDT", "token", "erc20", "Tether USD"),
            "0x6b175474e89094c44da98b954eedeac495271d0f": ProtocolInfo("DAI", "token", "erc20", "Dai Stablecoin"),
            "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2": ProtocolInfo("WETH", "token", "erc20", "Wrapped Ether"),
            "0x2260fac5e5542a773aa44fbcfedf7c193bc2c599": ProtocolInfo("WBTC", "token", "erc20", "Wrapped Bitcoin"),
            "0x7d1afa7b718fb893db30a3abc0cfc608aacfebb0": ProtocolInfo("MATIC", "token", "erc20", "Polygon Token"),
            "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913": ProtocolInfo("USDC.e", "token", "erc20", "Bridged USDC"),
            
            # Additional Bridge/Router contracts
            "0xc4922d64a24675e16e1586e3e3aa56c06fabe907": ProtocolInfo("Cross-Chain Router", "bridge", "v1", "Cross-chain routing protocol"),
            "0x1682ae6375c4e4a97e4b583bc394c861a46d8962": ProtocolInfo("Socket Gateway", "bridge", "v1", "Socket protocol gateway"),
        }
    
    def _build_token_mapping(self) -> Dict[str, str]:
        """Build token symbol mapping"""
        return {
            "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48": "USDC",
            "0xdac17f958d2ee523a2206206994597c13d831ec7": "USDT", 
            "0x6b175474e89094c44da98b954eedeac495271d0f": "DAI",
            "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2": "WETH",
            "0x2260fac5e5542a773aa44fbcfedf7c193bc2c599": "WBTC",
            "0x7d1afa7b718fb893db30a3abc0cfc608aacfebb0": "MATIC",
            "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913": "USDC.e",
            "0x0000000000000000000000000000000000001010": "MATIC",
        }
    
    def identify_protocol(self, contract_address: str) -> ProtocolInfo:
        """Identify protocol from contract address"""
        address_lower = contract_address.lower()
        
        # Direct mapping lookup
        if address_lower in self.protocol_mapping:
            protocol_info = self.protocol_mapping[address_lower]
            logger.debug(f"Identified {contract_address} as {protocol_info.name} ({protocol_info.protocol_type})")
            return protocol_info
        
        # Fallback identification strategies
        protocol_info = self._fallback_identification(address_lower)
        
        if protocol_info:
            logger.debug(f"Fallback identified {contract_address} as {protocol_info.name}")
            return protocol_info
        
        # Default unknown protocol
        logger.debug(f"Could not identify protocol for {contract_address}")
        return ProtocolInfo("Unknown", "unknown", description="Unidentified contract")
    
    def _fallback_identification(self, address: str) -> Optional[ProtocolInfo]:
        """Fallback strategies for protocol identification"""
        
        # System contracts (zero address patterns)
        if address.startswith("0x000000000000000000000000000000000000"):
            if address == "0x0000000000000000000000000000000000000000":
                return ProtocolInfo("Zero Address", "system", "native", "Null/Burn address")
            elif address.endswith("1010"):
                return ProtocolInfo("Polygon", "system", "native", "Polygon system contract")
        
        # Pattern-based identification could be added here
        # For example, identifying contracts by bytecode patterns or other heuristics
        
        return None
    
    def get_token_symbol(self, contract_address: str) -> str:
        """Get token symbol for contract address"""
        address_lower = contract_address.lower()
        
        # Check direct token mapping
        if address_lower in self.token_mapping:
            return self.token_mapping[address_lower]
        
        # Check if it's in protocol mapping as a token
        if address_lower in self.protocol_mapping:
            protocol_info = self.protocol_mapping[address_lower]
            if protocol_info.protocol_type == "token":
                return protocol_info.name
        
        # Return address if unknown
        return contract_address[:6] + "..." + contract_address[-4:]
    
    def is_token_contract(self, contract_address: str) -> bool:
        """Check if contract is a known token"""
        address_lower = contract_address.lower()
        
        # Check token mapping
        if address_lower in self.token_mapping:
            return True
        
        # Check protocol mapping for token type
        if address_lower in self.protocol_mapping:
            return self.protocol_mapping[address_lower].protocol_type == "token"
        
        return False
    
    def get_protocol_stats(self) -> Dict[str, Any]:
        """Get statistics about known protocols"""
        stats = {
            "total_protocols": len(self.protocol_mapping),
            "by_type": {},
            "tokens": len(self.token_mapping)
        }
        
        for protocol_info in self.protocol_mapping.values():
            ptype = protocol_info.protocol_type
            stats["by_type"][ptype] = stats["by_type"].get(ptype, 0) + 1
        
        return stats