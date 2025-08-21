"""
Event Decoder Module  
Decodes blockchain event logs into human-readable format
"""

import logging
from typing import Dict, Any, Optional, List
from eth_abi import decode
from src.protocol_identifier import ProtocolInfo
from src.event_signatures import EventSignatureRegistry

logger = logging.getLogger(__name__)

class EventDecoder:
    """Decodes blockchain events from raw logs"""
    
    def __init__(self):
        self.signature_registry = EventSignatureRegistry()
        self.protocol_identifier = None  # Will be injected
    
    def decode_event(self, log: Dict[str, Any], protocol_info: ProtocolInfo) -> Optional[Dict[str, Any]]:
        """Decode a single event log"""
        try:
            topics = log.get('topics', [])
            data = log.get('data', '0x')
            
            if not topics or not topics[0]:
                return None
            
            event_signature = topics[0]
            
            # Get event info from signature registry
            event_info = self.signature_registry.get_event_info(event_signature)
            
            if not event_info:
                logger.debug(f"Unknown event signature: {event_signature}")
                return self._create_unknown_event(log, protocol_info)
            
            # Decode event data
            decoded_data = self._decode_event_data(event_info, topics, data)
            
            if decoded_data is None:
                logger.debug(f"Failed to decode event data for {event_info['name']}")
                return self._create_unknown_event(log, protocol_info)
            
            # Create human readable description
            human_readable = self._create_human_readable(
                event_info['name'], decoded_data, protocol_info, log
            )
            
            # Build complete event object
            decoded_event = {
                "transactionHash": log.get('transactionHash', ''),
                "blockNumber": log.get('blockNumber', 0),
                "logIndex": log.get('logIndex', 0),
                "protocol": protocol_info.name,
                "protocolType": protocol_info.protocol_type,
                "contractAddress": log.get('address', ''),
                "eventName": event_info['name'],
                "eventSignature": event_signature,
                "decodedData": decoded_data,
                "humanReadable": human_readable
            }
            
            logger.debug(f"Successfully decoded {event_info['name']} event")
            return decoded_event
            
        except Exception as e:
            logger.error(f"Error decoding event: {str(e)}")
            return self._create_unknown_event(log, protocol_info)
    
    def _decode_event_data(self, event_info: Dict[str, Any], topics: List[str], data: str) -> Optional[Dict[str, Any]]:
        """Decode event data using ABI information"""
        try:
            abi_inputs = event_info.get('inputs', [])
            
            # Separate indexed and non-indexed parameters
            indexed_params = []
            non_indexed_params = []
            indexed_values = topics[1:]  # Skip event signature
            
            for param in abi_inputs:
                if param.get('indexed', False):
                    indexed_params.append(param)
                else:
                    non_indexed_params.append(param)
            
            decoded_data = {}
            
            # Decode indexed parameters from topics
            for i, param in enumerate(indexed_params):
                if i < len(indexed_values) and indexed_values[i] is not None:
                    value = self._decode_parameter(param, indexed_values[i])
                    decoded_data[param['name']] = value
                else:
                    decoded_data[param['name']] = None
            
            # Decode non-indexed parameters from data
            if non_indexed_params and data and data != '0x':
                try:
                    param_types = [param['type'] for param in non_indexed_params]
                    param_names = [param['name'] for param in non_indexed_params]
                    
                    # Remove '0x' prefix and decode
                    data_bytes = bytes.fromhex(data[2:] if data.startswith('0x') else data)
                    decoded_values = decode(param_types, data_bytes)
                    
                    for name, value in zip(param_names, decoded_values):
                        decoded_data[name] = str(value) if not isinstance(value, str) else value
                        
                except Exception as e:
                    logger.debug(f"Failed to decode non-indexed parameters: {str(e)}")
                    # Try to decode as basic types
                    for param in non_indexed_params:
                        decoded_data[param['name']] = data
            
            return decoded_data
            
        except Exception as e:
            logger.debug(f"Error in _decode_event_data: {str(e)}")
            return None
    
    def _decode_parameter(self, param: Dict[str, Any], topic_value: str) -> Any:
        """Decode a single parameter from topic"""
        try:
            param_type = param['type']
            
            if param_type == 'address':
                # Address is padded to 32 bytes, take last 20 bytes
                return '0x' + topic_value[-40:]
            elif param_type.startswith('uint') or param_type.startswith('int'):
                # Convert hex to integer
                return str(int(topic_value, 16))
            elif param_type == 'bool':
                return int(topic_value, 16) == 1
            elif param_type.startswith('bytes'):
                return topic_value
            else:
                # Default to hex string
                return topic_value
                
        except Exception as e:
            logger.debug(f"Error decoding parameter {param['name']}: {str(e)}")
            return topic_value
    
    def _create_human_readable(self, event_name: str, decoded_data: Dict[str, Any], 
                             protocol_info: ProtocolInfo, log: Dict[str, Any]) -> Dict[str, Any]:
        """Create human-readable description of the event"""
        
        # Import here to avoid circular import
        from src.protocol_identifier import ProtocolIdentifier
        if not self.protocol_identifier:
            self.protocol_identifier = ProtocolIdentifier()
        
        try:
            if event_name == "Transfer":
                return self._decode_transfer_event(decoded_data, protocol_info, log)
            elif event_name == "Approval":
                return self._decode_approval_event(decoded_data, protocol_info, log)
            elif event_name == "Swap":
                return self._decode_swap_event(decoded_data, protocol_info, log)
            elif event_name == "Deposit":
                return self._decode_deposit_event(decoded_data, protocol_info, log)
            elif event_name == "Withdraw":
                return self._decode_withdraw_event(decoded_data, protocol_info, log)
            elif event_name == "Mint":
                return self._decode_mint_event(decoded_data, protocol_info, log)
            else:
                return self._decode_generic_event(event_name, decoded_data, protocol_info, log)
                
        except Exception as e:
            logger.debug(f"Error creating human readable for {event_name}: {str(e)}")
            return {"action": f"{event_name} event on {protocol_info.name}", "details": str(decoded_data)}
    
    def _decode_transfer_event(self, data: Dict[str, Any], protocol_info: ProtocolInfo, log: Dict[str, Any]) -> Dict[str, Any]:
        """Decode Transfer event"""
        from_addr = data.get('from', '0x0')
        to_addr = data.get('to', '')
        value = data.get('value', '0')
        
        # Format addresses
        from_formatted = self._format_address(from_addr)
        to_formatted = self._format_address(to_addr)
        
        # Get token info
        token_symbol = self.protocol_identifier.get_token_symbol(log.get('address', ''))
        amount_formatted = self._format_amount(value, token_symbol)
        
        # Determine action type
        if from_addr == '0x0000000000000000000000000000000000000000':
            action = f"Minted {amount_formatted} to {to_formatted}"
        elif to_addr == '0x0000000000000000000000000000000000000000':
            action = f"Burned {amount_formatted} from {from_formatted}"
        else:
            action = f"Transferred {amount_formatted} from {from_formatted} to {to_formatted}"
        
        return {
            "action": action,
            "from": from_formatted,
            "to": to_formatted,
            "amount": amount_formatted,
            "token": token_symbol
        }
    
    def _decode_approval_event(self, data: Dict[str, Any], protocol_info: ProtocolInfo, log: Dict[str, Any]) -> Dict[str, Any]:
        """Decode Approval event"""
        owner = self._format_address(data.get('owner', ''))
        spender = self._format_address(data.get('spender', ''))
        value = data.get('value', '0')
        
        token_symbol = self.protocol_identifier.get_token_symbol(log.get('address', ''))
        amount_formatted = self._format_amount(value, token_symbol)
        
        return {
            "action": f"Approved {spender} to spend {amount_formatted}",
            "owner": owner,
            "spender": spender,
            "amount": amount_formatted,
            "token": token_symbol
        }
    
    def _decode_swap_event(self, data: Dict[str, Any], protocol_info: ProtocolInfo, log: Dict[str, Any]) -> Dict[str, Any]:
        """Decode Swap event"""
        sender = self._format_address(data.get('sender', ''))
        recipient = self._format_address(data.get('recipient', data.get('to', '')))
        
        # Handle different swap event formats
        if 'amount0' in data and 'amount1' in data:
            # Uniswap V3 style
            amount0 = data.get('amount0', '0')
            amount1 = data.get('amount1', '0')
            return {
                "action": f"Swapped tokens on {protocol_info.name}",
                "sender": sender,
                "recipient": recipient,
                "amount0": amount0,
                "amount1": amount1
            }
        else:
            # Generic swap
            return {
                "action": f"Token swap on {protocol_info.name}",
                "sender": sender,
                "recipient": recipient,
                "details": str(data)
            }
    
    def _decode_deposit_event(self, data: Dict[str, Any], protocol_info: ProtocolInfo, log: Dict[str, Any]) -> Dict[str, Any]:
        """Decode Deposit event"""
        user = self._format_address(data.get('user', data.get('from', '')))
        amount = data.get('amount', data.get('value', '0'))
        
        return {
            "action": f"Deposited to {protocol_info.name}",
            "user": user,
            "amount": amount,
            "protocol": protocol_info.name
        }
    
    def _decode_withdraw_event(self, data: Dict[str, Any], protocol_info: ProtocolInfo, log: Dict[str, Any]) -> Dict[str, Any]:
        """Decode Withdraw event"""
        user = self._format_address(data.get('user', data.get('to', '')))
        amount = data.get('amount', data.get('value', '0'))
        
        return {
            "action": f"Withdrew from {protocol_info.name}",
            "user": user,
            "amount": amount,
            "protocol": protocol_info.name
        }
    
    def _decode_mint_event(self, data: Dict[str, Any], protocol_info: ProtocolInfo, log: Dict[str, Any]) -> Dict[str, Any]:
        """Decode Mint event"""
        to_addr = self._format_address(data.get('to', ''))
        amount = data.get('amount', data.get('value', '0'))
        token_symbol = self.protocol_identifier.get_token_symbol(log.get('address', ''))
        
        return {
            "action": f"Minted {self._format_amount(amount, token_symbol)}",
            "to": to_addr,
            "amount": self._format_amount(amount, token_symbol),
            "token": token_symbol
        }
    
    def _decode_generic_event(self, event_name: str, data: Dict[str, Any], 
                            protocol_info: ProtocolInfo, log: Dict[str, Any]) -> Dict[str, Any]:
        """Decode generic event"""
        return {
            "action": f"{event_name} event on {protocol_info.name}",
            "protocol": protocol_info.name,
            "data": data
        }
    
    def _format_address(self, address: str) -> str:
        """Format address for display"""
        if not address or address == '0x0000000000000000000000000000000000000000':
            return '0x0000...'
        return f"{address[:6]}...{address[-4:]}"
    
    def _format_amount(self, amount_str: str, token_symbol: str) -> str:
        """Format amount for display"""
        try:
            amount = int(amount_str) if amount_str else 0
            
            # Common token decimals
            decimals_map = {
                'USDC': 6,
                'USDT': 6, 
                'DAI': 18,
                'WETH': 18,
                'WBTC': 8,
                'MATIC': 18
            }
            
            decimals = decimals_map.get(token_symbol, 18)
            formatted = amount / (10 ** decimals)
            
            # Format based on size
            if formatted == 0:
                return "0"
            elif formatted < 0.001:
                return f"{formatted:.8f}"
            elif formatted < 1:
                return f"{formatted:.4f}"
            else:
                return f"{formatted:.3f}"
                
        except (ValueError, TypeError):
            return amount_str
    
    def _create_unknown_event(self, log: Dict[str, Any], protocol_info: ProtocolInfo) -> Dict[str, Any]:
        """Create unknown event structure"""
        return {
            "transactionHash": log.get('transactionHash', ''),
            "blockNumber": log.get('blockNumber', 0),
            "logIndex": log.get('logIndex', 0),
            "protocol": protocol_info.name,
            "protocolType": protocol_info.protocol_type,
            "contractAddress": log.get('address', ''),
            "eventName": "Unknown Event",
            "eventSignature": log.get('topics', [None])[0] if log.get('topics') else None,
            "rawData": {
                "topics": log.get('topics', []),
                "data": log.get('data', '')
            },
            "note": "Could not decode event signature"
        }