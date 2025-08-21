#!/usr/bin/env python3
"""
Blockchain Event Log Decoder
Main application for decoding DeFi protocol events from raw transaction logs
"""

import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path

from src.protocol_identifier import ProtocolIdentifier
from src.event_decoder import EventDecoder
from src.output_generator import OutputGenerator
from src.utils import setup_logging, load_json_data

logger = setup_logging()

@dataclass
class ProcessingStats:
    total_logs_processed: int = 0
    total_events_decoded: int = 0
    processing_time: float = 0.0
    protocols_identified: Dict[str, List[str]] = None
    event_type_distribution: Dict[str, int] = None
    
    def __post_init__(self):
        if self.protocols_identified is None:
            self.protocols_identified = {"lending": [], "dex": [], "system": [], "unknown": 0}
        if self.event_type_distribution is None:
            self.event_type_distribution = {}

class BlockchainEventDecoder:
    """Main class for decoding blockchain event logs"""
    
    def __init__(self):
        self.protocol_identifier = ProtocolIdentifier()
        self.event_decoder = EventDecoder()
        self.output_generator = OutputGenerator()
        self.stats = ProcessingStats()
    
    def process_logs(self, logs_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process all logs and decode events"""
        start_time = time.time()
        
        logs = logs_data.get('logs', [])
        wallet_address = logs_data.get('wallet', '')
        
        logger.info(f"Processing {len(logs)} logs for wallet {wallet_address}")
        
        # Initialize results structure
        results = {
            "lending": [],
            "dex": [],
            "system": [],
            "token": [],
            "bridge": [],
            "unknown": []
        }
        
        protocol_counts = {"lending": set(), "dex": set(), "system": set(), "token": set(),"bridge": set()}
        event_distribution = {}
        decoded_count = 0
        
        for log in logs:
            try:
                # Identify protocol
                protocol_info = self.protocol_identifier.identify_protocol(log['address'])
                
                # Decode event
                decoded_event = self.event_decoder.decode_event(log, protocol_info)
                
                if decoded_event:
                    protocol_type = decoded_event.get('protocolType', 'unknown')
                    protocol_name = decoded_event.get('protocol', 'Unknown')
                    event_name = decoded_event.get('eventName', 'Unknown Event')
                    
                    # Add to results
                    if protocol_type in results:
                        results[protocol_type].append(decoded_event)
                    else:
                        results['unknown'].append(decoded_event)
                    
                    # Update statistics
                    if protocol_type != 'unknown':
                        protocol_counts[protocol_type].add(protocol_name)
                    
                    event_distribution[event_name] = event_distribution.get(event_name, 0) + 1
                    decoded_count += 1
                    
                else:
                    # Add to unknown if decoding failed
                    unknown_event = self._create_unknown_event(log)
                    results['unknown'].append(unknown_event)
                    event_distribution['Unknown'] = event_distribution.get('Unknown', 0) + 1
                    
            except Exception as e:
                logger.error(f"Error processing log {log.get('logIndex', 'unknown')}: {str(e)}")
                unknown_event = self._create_unknown_event(log)
                results['unknown'].append(unknown_event)
                event_distribution['Unknown'] = event_distribution.get('Unknown', 0) + 1
        
        # Update statistics
        processing_time = time.time() - start_time
        self.stats.total_logs_processed = len(logs)
        self.stats.total_events_decoded = decoded_count
        self.stats.processing_time = processing_time
        self.stats.protocols_identified = {
            "lending": list(protocol_counts["lending"]),
            "dex": list(protocol_counts["dex"]),
            "system": list(protocol_counts["system"]),
            "token": list(protocol_counts["token"]),
            "bridge": list(protocol_counts["bridge"]),
            "unknown": len(results['unknown'])
        }
        self.stats.event_type_distribution = event_distribution
        
        logger.info(f"Processing completed in {processing_time:.2f}s")
        logger.info(f"Decoded {decoded_count}/{len(logs)} events")
        
        return results
    
    def _create_unknown_event(self, log: Dict[str, Any]) -> Dict[str, Any]:
        """Create an unknown event structure for failed decoding"""
        return {
            "transactionHash": log.get('transactionHash', ''),
            "blockNumber": log.get('blockNumber', 0),
            "logIndex": log.get('logIndex', 0),
            "protocol": "Unknown",
            "protocolType": "unknown",
            "contractAddress": log.get('address', ''),
            "eventName": "Unknown Event",
            "eventSignature": log.get('topics', [None])[0] if log.get('topics') else None,
            "rawData": {
                "topics": log.get('topics', []),
                "data": log.get('data', '')
            },
            "note": "Could not identify protocol or decode event signature"
        }
    
    def generate_output(self, decoded_events: Dict[str, Any]) -> Dict[str, Any]:
        """Generate final output with summary and events"""
        return self.output_generator.generate_output(decoded_events, self.stats)

def main():
    """Main function"""
    try:
        # Load sample data
        logger.info("Loading sample data...")
        sample_file = Path("data/sample.json")
        
        if not sample_file.exists():
            logger.error(f"Sample file not found: {sample_file}")
            return
        
        logs_data = load_json_data(sample_file)
        
        # Initialize decoder
        decoder = BlockchainEventDecoder()
        
        # Process logs
        logger.info("Starting event decoding...")
        decoded_events = decoder.process_logs(logs_data)
        
        # Generate output
        output = decoder.generate_output(decoded_events)
        
        # Save results
        output_file = Path("output/decoded_events.json")
        output_file.parent.mkdir(exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(output, f, indent=2)
        
        logger.info(f"Results saved to {output_file}")
        
        # Print summary
        summary = output['summary']
        print("\n" + "="*50)
        print("DECODING SUMMARY")
        print("="*50)
        print(f"Total Logs Processed: {summary['totalLogsProcessed']}")
        print(f"Total Events Decoded: {summary['totalEventsDecoded']}")
        print(f"Processing Time: {decoder.stats.processing_time:.2f}s")
        print(f"Success Rate: {(summary['totalEventsDecoded']/summary['totalLogsProcessed']*100):.1f}%")
        
        print(f"\nProtocols Identified:")
        for ptype, protocols in summary['protocolsIdentified'].items():
            if isinstance(protocols, list):
                print(f"  {ptype}: {protocols}")
            else:
                print(f"  {ptype}: {protocols}")
        
        print(f"\nTop Event Types:")
        for event, count in list(summary['eventTypeDistribution'].items())[:10]:
            print(f"  {event}: {count}")
        
        print("="*50)
        
    except Exception as e:
        logger.error(f"Error in main: {str(e)}")
        raise

if __name__ == "__main__":
    main()