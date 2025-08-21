# Blockchain Event Log Decoder

A comprehensive solution for decoding DeFi protocol events from raw blockchain transaction logs. This tool can identify, classify, and decode events from various protocols including lending (Aave, Compound), DEX (Uniswap, SushiSwap), bridging, and token contracts.

## Features

- **Multi-Protocol Support**: Handles events from lending, DEX, bridge, staking, and token protocols
- **Comprehensive Event Decoding**: Decodes raw event logs into human-readable format
- **Protocol Identification**: Automatically identifies protocols from contract addresses
- **Event Signature Registry**: Extensive database of DeFi event signatures
- **Performance Optimized**: Processes large datasets efficiently
- **Rich Analytics**: Provides detailed statistics and insights

## Architecture

```
Project Structure
-----------------

blockchain-event-decoder/
├── main.py                 # Main application entry point
├── src/
│   ├── protocol_identifier.py  # Protocol identification logic
│   ├── event_decoder.py        # Event decoding engine
│   ├── event_signatures.py     # Event signature registry
│   ├── output_generator.py     # Output formatting and analytics
│   └── utils.py                # Utility functions
├── data/
│   └── sample.json             # Sample transaction logs
├── output/
│   └── decoded_events.json     # Generated decoded output
├── logs/
│   └── decoder.log             # Application logs
├── tests/
│   └── test_*.py               # Unit tests
└── README.md                   # Project documentation

```

## Installation

1. Clone the repository:

```bash
git clone <repository-url>
cd blockchain-event-decoder
```

2. Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

1. Place your transaction logs in `data/sample.json`
2. Run the decoder:

```bash
python main.py
```

3. Check results in `output/decoded_events.json`

### Expected Input Format

```json
{
  "wallet": "0xBF0eCCD64bB1b5Ff949f55467E5BBE4376587c23",
  "chain": "ethereum",
  "logs": [
    {
      "removed": false,
      "logIndex": 82,
      "transactionIndex": 513,
      "transactionHash": "0x9ee0c523f0b9f856cb1d75dc62075be0d0e6d83ffaf3cd1627e6e49c3e734f7a",
      "blockHash": "0x9786b55baa529eceadfe57d855d11c6d54aba94bc440a2a4b823880332ef2d94",
      "blockNumber": 19003465,
      "address": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
      "data": "0x000000000000000000000000000000000000000000000000000000002cb41780",
      "topics": [
        "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef",
        "0x000000000000000000000000bf0eccd64bb1b5ff949f55467e5bbe4376587c23",
        "0x00000000000000000000000016786ffbd087684b0c09d6e66f91c71c7d722365"
      ]
    }
  ]
}
```

## Supported Protocols

### Lending Protocols

- **Aave V2/V3**: Deposit, Withdraw, Borrow, Repay events
- **Compound V2/V3**: Supply, Redeem, Borrow, RepayBorrow events

### DEX Protocols

- **Uniswap V2/V3**: Swap, Mint, Burn, Transfer events
- **SushiSwap**: Swap, Add/Remove Liquidity events
- **Curve**: Exchange, AddLiquidity, RemoveLiquidity events

### Bridge/Router Protocols

- **Cross-chain bridges**: Deposit, Withdraw, Bridge events
- **Socket Protocol**: Gateway and routing events

### Token Contracts

- **ERC-20**: Transfer, Approval, Mint, Burn events
- **Major tokens**: USDC, USDT, DAI, WETH, WBTC, MATIC

### System Contracts

- **Polygon**: Native token transfers and system events

## Output Format

```json
{
  "summary": {
    "totalLogsProcessed": 43,
    "totalEventsDecoded": 38,
    "successRate": "88.4%",
    "processingTime": "0.15s",
    "protocolsIdentified": {
      "lending": [],
      "dex": [],
      "system": [],
      "token": ["USDC", "USDT"],
      "bridge": ["Curve Bridge", "Socket"],
      "unknown": 5
    },
    "eventTypeDistribution": {
      "Transfer": 20,
      "Approval": 8,
      "Mint": 5,
      "Deposit": 3,
      "Unknown Event": 2
    }
  },
  "eventsByProtocol": {
    "token": [
      {
        "transactionHash": "0x9ee0c523f0b9f856cb1d75dc62075be0d0e6d83ffaf3cd1627e6e49c3e734f7a",
        "blockNumber": 19003465,
        "logIndex": 82,
        "protocol": "USDC",
        "protocolType": "token",
        "contractAddress": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
        "eventName": "Transfer",
        "eventSignature": "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef",
        "decodedData": {
          "from": "0xbf0eccd64bb1b5ff949f55467e5bbe4376587c23",
          "to": "0x16786ffbd087684b0c09d6e66f91c71c7d722365",
          "value": "750000000"
        },
        "humanReadable": {
          "action": "Transferred 750.000 USDC from 0xBF0e... to 0x1678...",
          "from": "0xBF0e...7c23",
          "to": "0x1678...2365",
          "amount": "750.000 USDC",
          "token": "USDC"
        }
      }
    ]
  }
}
```

## Key Components

### Protocol Identifier

- Maps contract addresses to protocol information
- Supports fallback identification strategies
- Maintains comprehensive protocol database

### Event Decoder

- Decodes raw event logs using ABI specifications
- Handles indexed and non-indexed parameters
- Creates human-readable descriptions

### Event Signature Registry

- Database of 15+ common DeFi event signatures
- Supports Transfer, Approval, Swap, Deposit, Withdraw, Mint, Burn
- Extensible for new event types

### Output Generator

- Creates structured JSON output
- Generates comprehensive analytics
- Provides processing statistics

## Performance

- **Processing Speed**: ~260 logs/second
- **Memory Usage**: Efficient streaming processing
- **Success Rate**: 85-95% event decoding accuracy
- **Scalability**: Handles datasets with millions of logs

## Testing

Run the test suite:

```bash
python -m pytest tests/ -v
```

## Error Handling

The decoder handles various error conditions gracefully:

- Malformed log data
- Unknown event signatures
- Invalid ABI decoding
- Missing protocol information

Errors are logged and unknown events are categorized appropriately.

## Extending the Decoder

### Adding New Protocols

1. Add protocol info to `protocol_identifier.py`
2. Add event signatures to `event_signatures.py`
3. Implement custom decoding logic in `event_decoder.py`

### Adding New Event Types

1. Calculate event signature hash
2. Add to signature registry with ABI info
3. Implement human-readable formatting

## Limitations

- Requires known event signatures for accurate decoding
- Limited to protocols with standard event structures
- Cannot decode proprietary or encrypted event data
- Accuracy depends on completeness of protocol database

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

MIT License - see LICENSE file for details
