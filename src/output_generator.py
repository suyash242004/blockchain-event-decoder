"""
Output Generator Module
Generates structured JSON output with summaries and analytics
"""

import logging
from datetime import datetime
from typing import Dict, Any
from dataclasses import asdict

logger = logging.getLogger(__name__)

class OutputGenerator:
    """Generates structured output for decoded events"""
    
    def generate_output(self, decoded_events: Dict[str, Any], stats: Any) -> Dict[str, Any]:
        """Generate complete output with summary and events"""
        
        # Create summary section
        summary = self._create_summary(decoded_events, stats)
        
        # Clean up events for output
        events_by_protocol = self._organize_events(decoded_events)
        
        # Generate final output structure
        output = {
            "summary": summary,
            "eventsByProtocol": events_by_protocol
        }
        
        logger.info("Generated structured output")
        return output
    
    def _create_summary(self, decoded_events: Dict[str, Any], stats: Any) -> Dict[str, Any]:
        """Create summary section"""
        
        # Count total events
        total_events = sum(len(events) for events in decoded_events.values())
        
        # Get protocol counts
        protocols_identified = {
            "lending": [],
            "dex": [],
            "system": [],
            "token": [],
            "bridge": [],
            "unknown": 0
        }
        
        # Count events by type
        event_type_distribution = {}
        
        for protocol_type, events in decoded_events.items():
            for event in events:
                protocol_name = event.get('protocol', 'Unknown')
                event_name = event.get('eventName', 'Unknown Event')
                
                # Update protocol counts
                if protocol_type in protocols_identified and protocol_type != 'unknown':
                    if protocol_name not in protocols_identified[protocol_type]:
                        protocols_identified[protocol_type].append(protocol_name)
                elif protocol_type == 'unknown':
                    protocols_identified['unknown'] += 1
                
                # Update event distribution
                event_type_distribution[event_name] = event_type_distribution.get(event_name, 0) + 1
        
        # Sort event distribution by count
        event_type_distribution = dict(sorted(
            event_type_distribution.items(), 
            key=lambda x: x[1], 
            reverse=True
        ))
        
        summary = {
            "totalLogsProcessed": getattr(stats, 'total_logs_processed', 0),
            "totalEventsDecoded": total_events,
            "successRate": f"{(total_events/getattr(stats, 'total_logs_processed', 1)*100):.1f}%" if getattr(stats, 'total_logs_processed', 0) > 0 else "0%",
            "processingTime": f"{getattr(stats, 'processing_time', 0):.2f}s",
            "protocolsIdentified": protocols_identified,
            "eventTypeDistribution": event_type_distribution,
            "processingTimestamp": datetime.utcnow().isoformat() + "Z"
        }
        
        return summary
    
    def _organize_events(self, decoded_events: Dict[str, Any]) -> Dict[str, Any]:
        """Organize events by protocol type"""
        organized = {}
        
        for protocol_type, events in decoded_events.items():
            if events:  # Only include non-empty categories
                organized[protocol_type] = []
                
                for event in events:
                    # Clean up event for output
                    cleaned_event = self._clean_event(event)
                    organized[protocol_type].append(cleaned_event)
        
        return organized
    
    def _clean_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Clean up event for final output"""
        
        # Ensure all required fields are present
        cleaned = {
            "transactionHash": event.get('transactionHash', ''),
            "blockNumber": event.get('blockNumber', 0),
            "logIndex": event.get('logIndex', 0),
            "protocol": event.get('protocol', 'Unknown'),
            "protocolType": event.get('protocolType', 'unknown'),
            "contractAddress": event.get('contractAddress', ''),
            "eventName": event.get('eventName', 'Unknown Event'),
            "eventSignature": event.get('eventSignature', ''),
        }
        
        # Add decoded data if present
        if 'decodedData' in event and event['decodedData']:
            cleaned['decodedData'] = event['decodedData']
        
        # Add human readable if present
        if 'humanReadable' in event and event['humanReadable']:
            cleaned['humanReadable'] = event['humanReadable']
        
        # Add raw data for unknown events
        if 'rawData' in event:
            cleaned['rawData'] = event['rawData']
        
        # Add notes if present
        if 'note' in event:
            cleaned['note'] = event['note']
        
        return cleaned
    
    def generate_analytics_report(self, decoded_events: Dict[str, Any]) -> Dict[str, Any]:
        """Generate additional analytics"""
        
        analytics = {
            "protocolUsage": self._analyze_protocol_usage(decoded_events),
            "eventPatterns": self._analyze_event_patterns(decoded_events),
            "addressAnalytics": self._analyze_addresses(decoded_events),
            "volumeAnalytics": self._analyze_volumes(decoded_events)
        }
        
        return analytics
    
    def _analyze_protocol_usage(self, decoded_events: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze protocol usage patterns"""
        
        protocol_stats = {}
        
        for protocol_type, events in decoded_events.items():
            for event in events:
                protocol = event.get('protocol', 'Unknown')
                
                if protocol not in protocol_stats:
                    protocol_stats[protocol] = {
                        "totalEvents": 0,
                        "protocolType": event.get('protocolType', 'unknown'),
                        "eventTypes": {},
                        "contracts": set()
                    }
                
                protocol_stats[protocol]["totalEvents"] += 1
                
                event_name = event.get('eventName', 'Unknown')
                protocol_stats[protocol]["eventTypes"][event_name] = \
                    protocol_stats[protocol]["eventTypes"].get(event_name, 0) + 1
                
                contract = event.get('contractAddress', '')
                if contract:
                    protocol_stats[protocol]["contracts"].add(contract)
        
        # Convert sets to lists for JSON serialization
        for protocol in protocol_stats:
            protocol_stats[protocol]["contracts"] = list(protocol_stats[protocol]["contracts"])
            protocol_stats[protocol]["uniqueContracts"] = len(protocol_stats[protocol]["contracts"])
        
        return protocol_stats
    
    def _analyze_event_patterns(self, decoded_events: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze event patterns and sequences"""
        
        patterns = {
            "eventSequences": [],
            "commonPatterns": {},
            "timeDistribution": {}
        }
        
        # Collect all events with block numbers
        all_events = []
        for events in decoded_events.values():
            all_events.extend(events)
        
        # Sort by block number
        all_events.sort(key=lambda x: x.get('blockNumber', 0))
        
        # Analyze sequences
        if len(all_events) > 1:
            for i in range(len(all_events) - 1):
                current_event = all_events[i].get('eventName', 'Unknown')
                next_event = all_events[i + 1].get('eventName', 'Unknown')
                sequence = f"{current_event} -> {next_event}"
                
                patterns["commonPatterns"][sequence] = \
                    patterns["commonPatterns"].get(sequence, 0) + 1
        
        return patterns
    
    def _analyze_addresses(self, decoded_events: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze address involvement"""
        
        address_stats = {
            "uniqueAddresses": set(),
            "mostActiveAddresses": {},
            "contractInteractions": {}
        }
        
        for events in decoded_events.values():
            for event in events:
                # Collect addresses from decoded data
                decoded_data = event.get('decodedData', {})
                
                for key, value in decoded_data.items():
                    if isinstance(value, str) and value.startswith('0x') and len(value) == 42:
                        address_stats["uniqueAddresses"].add(value)
                        
                        if value not in address_stats["mostActiveAddresses"]:
                            address_stats["mostActiveAddresses"][value] = 0
                        address_stats["mostActiveAddresses"][value] += 1
                
                # Track contract interactions
                contract = event.get('contractAddress', '')
                if contract:
                    if contract not in address_stats["contractInteractions"]:
                        address_stats["contractInteractions"][contract] = {
                            "protocol": event.get('protocol', 'Unknown'),
                            "eventCount": 0,
                            "eventTypes": set()
                        }
                    
                    address_stats["contractInteractions"][contract]["eventCount"] += 1
                    address_stats["contractInteractions"][contract]["eventTypes"].add(
                        event.get('eventName', 'Unknown')
                    )
        
        # Convert sets to lists and counts
        address_stats["totalUniqueAddresses"] = len(address_stats["uniqueAddresses"])
        address_stats["uniqueAddresses"] = list(address_stats["uniqueAddresses"])
        
        # Convert event types sets to lists
        for contract in address_stats["contractInteractions"]:
            address_stats["contractInteractions"][contract]["eventTypes"] = \
                list(address_stats["contractInteractions"][contract]["eventTypes"])
        
        return address_stats
    
    def _analyze_volumes(self, decoded_events: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze transaction volumes where possible"""
        
        volume_stats = {
            "transferVolumes": {},
            "totalTransfers": 0,
            "largestTransfers": []
        }
        
        transfers = []
        
        for events in decoded_events.values():
            for event in events:
                if event.get('eventName') == 'Transfer':
                    decoded_data = event.get('decodedData', {})
                    value = decoded_data.get('value', '0')
                    
                    try:
                        amount = int(value) if value else 0
                        if amount > 0:
                            transfers.append({
                                "amount": amount,
                                "contract": event.get('contractAddress', ''),
                                "protocol": event.get('protocol', 'Unknown'),
                                "blockNumber": event.get('blockNumber', 0),
                                "transactionHash": event.get('transactionHash', '')
                            })
                    except (ValueError, TypeError):
                        continue
        
        # Sort transfers by amount
        transfers.sort(key=lambda x: x['amount'], reverse=True)
        
        volume_stats["totalTransfers"] = len(transfers)
        volume_stats["largestTransfers"] = transfers[:10]  # Top 10
        
        # Volume by protocol
        for transfer in transfers:
            protocol = transfer['protocol']
            if protocol not in volume_stats["transferVolumes"]:
                volume_stats["transferVolumes"][protocol] = {
                    "count": 0,
                    "totalAmount": 0
                }
            
            volume_stats["transferVolumes"][protocol]["count"] += 1
            volume_stats["transferVolumes"][protocol]["totalAmount"] += transfer['amount']
        
        return volume_stats