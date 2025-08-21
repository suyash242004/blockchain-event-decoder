#!/usr/bin/env python3
"""
Test cases for the blockchain event decoder
"""

import unittest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from protocol_identifier import ProtocolIdentifier, ProtocolInfo
from event_decoder import EventDecoder
from event_signatures import EventSignatureRegistry
from output_generator import OutputGenerator
from utils import validate_log_structure, format_address, wei_to_ether

class TestProtocolIdentifier(unittest.TestCase):
    """Test protocol identification functionality"""
    
    def setUp(self):
        self.identifier = ProtocolIdentifier()
    
    def test_known_token_identification(self):
        """Test identification of known token contracts"""
        usdc_address = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"
        protocol_info = self.identifier.identify_protocol(usdc_address)
        
        self.assertEqual(protocol_info.name, "USDC")
        self.assertEqual(protocol_info.protocol_type, "token")
    
    def test_unknown_protocol_fallback(self):
        """Test fallback for unknown protocols"""
        unknown_address = "0x1234567890123456789012345678901234567890"
        protocol_info = self.identifier.identify_protocol(unknown_address)
        
        self.assertEqual(protocol_info.name, "Unknown")
        self.assertEqual(protocol_info.protocol_type, "unknown")
    
    def test_system_contract_identification(self):
        """Test identification of system contracts"""
        polygon_address = "0x0000000000000000000000000000000000001010"
        protocol_info = self.identifier.identify_protocol(polygon_address)
        
        self.assertEqual(protocol_info.name, "Polygon")
        self.assertEqual(protocol_info.protocol_type, "system")
    
    def test_token_symbol_mapping(self):
        """Test token symbol retrieval"""
        usdc_address = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"
        symbol = self.identifier.get_token_symbol(usdc_address)
        
        self.assertEqual(symbol, "USDC")
    
    def test_is_token_contract(self):
        """Test token contract detection"""
        usdc_address = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"
        self.assertTrue(self.identifier.is_token_contract(usdc_address))
        
        unknown_address = "0x1234567890123456789012345678901234567890"
        self.assertFalse(self.identifier.is_token_contract(unknown_address))

class TestEventSignatureRegistry(unittest.TestCase):
    """Test event signature registry functionality"""
    
    def setUp(self):
        self.registry = EventSignatureRegistry()
    
    def test_transfer_signature(self):
        """Test Transfer event signature lookup"""
        transfer_sig = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
        event_info = self.registry.get_event_info(transfer_sig)
        
        self.assertIsNotNone(event_info)
        self.assertEqual(event_info['name'], "Transfer")
        self.assertEqual(len(event_info['inputs']), 3)
    
    def test_approval_signature(self):
        """Test Approval event signature lookup"""
        approval_sig = "0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925"
        event_info = self.registry.get_event_info(approval_sig)
        
        self.assertIsNotNone(event_info)
        self.assertEqual(event_info['name'], "Approval")
    
    def test_unknown_signature(self):
        """Test handling of unknown signatures"""
        unknown_sig = "0x1234567890123456789012345678901234567890123456789012345678901234"
        event_info = self.registry.get_event_info(unknown_sig)
        
        self.assertIsNone(event_info)
    
    def test_signature_stats(self):
        """Test signature statistics generation"""
        stats = self.registry.get_signature_stats()
        
        self.assertIn('total_signatures', stats)
        self.assertIn('by_protocol', stats)
        self.assertIn('event_names', stats)
        self.assertGreater(stats['total_signatures'], 0)

class TestEventDecoder(unittest.TestCase):
    """Test event decoding functionality"""
    
    def setUp(self):
        self.decoder = EventDecoder()
        self.protocol_info = ProtocolInfo("USDC", "token", "erc20", "USD Coin")
    
    def test_transfer_event_decoding(self):
        """Test Transfer event decoding"""
        log = {
            "address": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
            "topics": [
                "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef",
                "0x000000000000000000000000bf0eccd64bb1b5ff949f55467e5bbe4376587c23",
                "0x00000000000000000000000016786ffbd087684b0c09d6e66f91c71c7d722365"
            ],
            "data": "0x000000000000000000000000000000000000000000000000000000002cb41780",
            "blockNumber": 19003465,
            "transactionHash": "0x9ee0c523f0b9f856cb1d75dc62075be0d0e6d83ffaf3cd1627e6e49c3e734f7a",
            "logIndex": 82
        }
        
        decoded = self.decoder.decode_event(log, self.protocol_info)
        
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded['eventName'], 'Transfer')
        self.assertEqual(decoded['protocol'], 'USDC')
        self.assertIn('decodedData', decoded)
        self.assertIn('humanReadable', decoded)
    
    def test_invalid_log_handling(self):
        """Test handling of invalid log data"""
        invalid_log = {
            "address": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
            "topics": [],  # Empty topics
            "data": "0x",
            "blockNumber": 19003465,
            "transactionHash": "0x9ee0c523f0b9f856cb1d75dc62075be0d0e6d83ffaf3cd1627e6e49c3e734f7a",
            "logIndex": 82
        }
        
        decoded = self.decoder.decode_event(invalid_log, self.protocol_info)
        
        # Should return None or unknown event
        self.assertTrue(decoded is None or decoded['eventName'] == 'Unknown Event')

class TestOutputGenerator(unittest.TestCase):
    """Test output generation functionality"""
    
    def setUp(self):
        self.generator = OutputGenerator()
    
    def test_summary_creation(self):
        """Test summary section generation"""
        # Mock stats object
        class MockStats:
            total_logs_processed = 10
            total_events_decoded = 8
            processing_time = 1.5
        
        decoded_events = {
            "token": [
                {"protocol": "USDC", "eventName": "Transfer", "protocolType": "token"},
                {"protocol": "USDT", "eventName": "Transfer", "protocolType": "token"}
            ],
            "unknown": [
                {"protocol": "Unknown", "eventName": "Unknown Event", "protocolType": "unknown"}
            ]
        }
        
        output = self.generator.generate_output(decoded_events, MockStats())
        
        self.assertIn('summary', output)
        self.assertIn('eventsByProtocol', output)
        
        summary = output['summary']
        self.assertEqual(summary['totalLogsProcessed'], 10)
        self.assertIn('protocolsIdentified', summary)
        self.assertIn('eventTypeDistribution', summary)

class TestUtils(unittest.TestCase):
    """Test utility functions"""
    
    def test_validate_log_structure(self):
        """Test log structure validation"""
        valid_log = {
            "address": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
            "topics": ["0xabc123"],
            "data": "0x123abc",
            "blockNumber": 123456,
            "transactionHash": "0x123abc456def"
        }
        
        self.assertTrue(validate_log_structure(valid_log))
        
        # Test invalid log
        invalid_log = {
            "address": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
            "topics": [],  # Empty topics
            "data": "0x123abc"
            # Missing required fields
        }
        
        self.assertFalse(validate_log_structure(invalid_log))
    
    def test_format_address(self):
        """Test address formatting"""
        address = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"
        formatted = format_address(address)
        
        self.assertEqual(formatted, "0xa0b8...eb48")
        
        # Test zero address
        zero_address = "0x0000000000000000000000000000000000000000"
        formatted_zero = format_address(zero_address)
        
        self.assertEqual(formatted_zero, "0x0000...")
    
    def test_wei_to_ether(self):
        """Test Wei to Ether conversion"""
        # Test USDC (6 decimals)
        usdc_amount = "1000000"  # 1 USDC
        converted = wei_to_ether(usdc_amount, 6)
        
        self.assertEqual(converted, 1.0)
        
        # Test ETH (18 decimals)
        eth_amount = "1000000000000000000"  # 1 ETH
        converted = wei_to_ether(eth_amount, 18)
        
        self.assertEqual(converted, 1.0)
        
        # Test invalid amount
        invalid_amount = "not_a_number"
        converted = wei_to_ether(invalid_amount, 18)
        
        self.assertEqual(converted, 0.0)

class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""
    
    def test_complete_processing_flow(self):
        """Test complete event processing flow"""
        # Sample log data
        sample_logs = {
            "wallet": "0xBF0eCCD64bB1b5Ff949f55467E5BBE4376587c23",
            "logs": [
                {
                    "address": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
                    "topics": [
                        "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef",
                        "0x000000000000000000000000bf0eccd64bb1b5ff949f55467e5bbe4376587c23",
                        "0x00000000000000000000000016786ffbd087684b0c09d6e66f91c71c7d722365"
                    ],
                    "data": "0x000000000000000000000000000000000000000000000000000000002cb41780",
                    "blockNumber": 19003465,
                    "transactionHash": "0x9ee0c523f0b9f856cb1d75dc62075be0d0e6d83ffaf3cd1627e6e49c3e734f7a",
                    "logIndex": 82
                }
            ]
        }
        
        # Import main decoder components
        from main import BlockchainEventDecoder
        
        # Initialize decoder
        decoder = BlockchainEventDecoder()
        
        # Process logs
        results = decoder.process_logs(sample_logs)
        
        # Verify results
        self.assertIsInstance(results, dict)
        self.assertIn('token', results)
        self.assertGreater(len(results['token']), 0)
        
        # Generate output
        output = decoder.generate_output(results)
        
        self.assertIn('summary', output)
        self.assertIn('eventsByProtocol', output)
        
        # Verify summary statistics
        summary = output['summary']
        self.assertGreater(summary['totalLogsProcessed'], 0)
        self.assertGreaterEqual(summary['totalEventsDecoded'], 0)

if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestProtocolIdentifier,
        TestEventSignatureRegistry, 
        TestEventDecoder,
        TestOutputGenerator,
        TestUtils,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print results summary
    print(f"\n{'='*50}")
    print("TEST SUMMARY")
    print(f"{'='*50}")
    print(f"Tests Run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success Rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print(f"\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print(f"\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback.split('Error:')[-1].strip()}")
    
    print(f"{'='*50}")
    
    # Exit with error code if tests failed
    exit_code = 0 if (len(result.failures) == 0 and len(result.errors) == 0) else 1
    exit(exit_code)