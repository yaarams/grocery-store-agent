# Grocery Store Agent

An intelligent grocery store agent that processes natural language orders and returns structured order summaries with pricing, availability, and item matching.

## Features

- **Natural Language Processing**: Parse free-text orders in multiple languages
- **Fuzzy Item Matching**: Match customer requests to catalog items using aliases
- **Availability Checking**: Handle out-of-stock and partial availability scenarios
- **Automatic Pricing**: Calculate line totals, subtotals, tax, and grand totals
- **Structured Output**: Return validated Pydantic models matching JSON schema
- **Two Implementation Approaches**: Traditional service-based and LLM-with-tools

## Architecture

The project follows a clean service-oriented architecture with two agent implementations:

```
├── agent.py                            # Agent v1: Use LLM for parsing only
├── agent2.py                           # Agent v2: LLM with tool calls
├── models.py                           # Pydantic models for data validation
├── tools.py                            # Inventory access utilities - given
├── services/
│   ├── parser.py                       # OrderParser - LLM-based order parsing
│   ├── resolver.py                     # OrderResolver - Regulare item resolution
│   └── resolver2.py                    # LLMOrderResolver - LLM-based resolution with tools
├── prompts/
│   ├── order_parser_prompt.py          # Few-shot prompts for order parsing
│   └── order_resolver_prompt.py        # Prompts for LLM-based resolution
├── tests/
│   ├── test_agent.py                   # Tests for agent v1
│   ├── test_agent2.py                  # Tests for agent v2
│   ├── run_tests.py                    # Custom test runner - the main for running tests
│   ├── test_orders.json                # Test order cases
│   └── results/                        # Test execution results
├── stock.json                          # Store inventory catalog
├── output_schema.json                  # JSON schema for output format
└── task.md                             # Original task specification
```

### Implementation Approaches

**Agent v1 (agent.py)**: Traditional service-based approach
- Uses OrderParser for LLM-based parsing
- Uses OrderResolver for programmatic item matching and calculation
- Direct tool calls from orchestration layer

**Agent v2 (agent2.py)**: LLM-with-tools approach
- Uses OrderParser for LLM-based parsing
- Uses LLMOrderResolver which gives the LLM access to tools
- LLM makes tool calls autonomously to resolve items and calculate totals

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up your OpenAI API key in `.env`:
```bash
OPENAI_API_KEY=your-key-here
```

## Usage

### Process a Single Order

**Using Agent v1 (traditional approach):**
```python
from agent import process_order

order = "2 dozen eggs and 1kg of apples"
result = process_order(order)

print(f"Grand Total: ${result['totals']['grand_total']:.2f}")
```

**Using Agent v2 (LLM-with-tools approach):**
```python
from agent2 import process_order

order = "2 dozen eggs and 1kg of apples"
result = process_order(order)

print(f"Grand Total: ${result['totals']['grand_total']:.2f}")
```

### Run All Tests

Using the custom test runner:
```bash
python tests/run_tests.py
```

Using pytest:
```bash
pytest tests/test_agent.py -v    # Test agent v1
pytest tests/test_agent2.py -v   # Test agent v2
```

### Run Manual Test Scripts

```bash
python tests/test_agent.py       # Test agent v1
python tests/test_agent2.py      # Test agent v2
```

## Test Cases

The `test_orders.json` file contains 11 test cases covering:

- **ORD01**: Standard order with available items
- **ORD02**: Order with out-of-stock items (Greek yogurt)
- **ORD03**: Simple order with specific quantities
- **ORD04**: Large quantity order
- **ORD05**: Mixed units and quantities
- **ORD06**: Alternative quantity notation (x3)
- **ORD07**: Items not in catalog (strawberries, blueberries, raspberries)
- **ORD08**: Quantities exceeding stock (partial availability)
- **ORD09-11**: Various edge cases

## Output Schema

The agent returns a structured response following this schema:

```json
{
  "customer_order": "original order text",
  "resolved_items": [
    {
      "requested": "2 kg apple",
      "matched_item": "Gala Apples",
      "item_id": "FRT003",
      "quantity": 2,
      "unit": "kg",
      "unit_price": 3.99,
      "currency": "USD",
      "status": "available",
      "line_total": 7.98
    }
  ],
  "totals": {
    "subtotal": 7.98,
    "tax_rate": 0.1,
    "tax": 0.80,
    "grand_total": 8.78,
    "currency": "USD"
  },
  "unresolved": []
}
```

## Configuration

### Tax Rate

**Agent v1:**
```python
# In agent.py
resolver = OrderResolver(tax_rate=0.15)  # 15% tax
```

**Agent v2:**
```python
# Tax rate is handled by the LLM in resolver2.py
# Default is 10% (0.1) as specified in the prompt
```

### LLM Model

Change the model for parsing and resolution:
```python
# In agent.py or agent2.py
parser = OrderParser(model="gpt-4o")
resolver = LLMOrderResolver(model="gpt-4o")  # For agent2 only
```

## Development

### Adding New Tests

Add test cases to `tests/test_orders.json`:
```json
{
  "id": "ORD12",
  "text": "your test order here"
}
```

### Extending Services

- **OrderParser** (`services/parser.py`): Modify parsing logic and prompts
- **OrderResolver** (`services/resolver.py`): Change traditional resolution logic
- **LLMOrderResolver** (`services/resolver2.py`): Modify LLM-based resolution with tools
- **Models** (`models.py`): Add new Pydantic models for data validation
- **Tools** (`tools.py`): Add new inventory access functions
- **Prompts**: Update few-shot examples in `prompts/` directory

### Project Structure Details

**Core Components:**
- `agent.py` / `agent2.py`: Main entry points with `process_order()` function
- `models.py`: Pydantic models (ParsedItem, ParsedOrder, ResolvedItem, Totals, SmartOrderSummary)
- `tools.py`: Inventory utilities (get_stock, get_item, search_items, check_availability)

**Services:**
- `services/parser.py`: LLM-based natural language order parsing
- `services/resolver.py`: Traditional programmatic item resolution
- `services/resolver2.py`: LLM-based resolution with autonomous tool calling

**Configuration:**
- `.env`: OpenAI API key configuration
- `stock.json`: Store inventory with 12 items
- `output_schema.json`: JSON schema for validation
