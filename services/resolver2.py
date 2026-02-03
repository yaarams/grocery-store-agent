"""Order resolution service using LLM with tools."""

import os
import json
from typing import Dict, Any
from dotenv import load_dotenv
from openai import OpenAI
from models import ParsedOrder, SmartOrderSummary
from prompts.order_resolver_prompt import ORDER_RESOLVER_PROMPT
from tools import get_item, check_availability

load_dotenv()


class LLMOrderResolver:
    """Service for resolving orders using LLM with tool calls."""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini"):
        """
        Initialize the LLM order resolver.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: OpenAI model to use
        """
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.model = model
        self.tools = self._define_tools()
    
    def _define_tools(self) -> list[Dict[str, Any]]:
        """Define the tools available to the LLM."""
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_item",
                    "description": "Search for an item in the catalog by name or alias. Returns item details if found.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Item name or alias to search for"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "check_availability",
                    "description": "Check if requested quantity of an item is available in stock.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "item_id": {
                                "type": "string",
                                "description": "Item identifier (e.g., 'EGG001')"
                            },
                            "requested_qty": {
                                "type": "number",
                                "description": "Requested quantity"
                            }
                        },
                        "required": ["item_id", "requested_qty"]
                    }
                }
            }
        ]
    
    def _execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Execute a tool function."""
        if tool_name == "get_item":
            return get_item(arguments["query"])
        elif tool_name == "check_availability":
            return check_availability(arguments["item_id"], arguments["requested_qty"])
        else:
            raise ValueError(f"Unknown tool: {tool_name}")
    
    def resolve_order(self, customer_order: str, parsed_order: ParsedOrder) -> SmartOrderSummary:
        """
        Resolve parsed order using LLM with tools and structured output.
        
        Args:
            customer_order: Original customer order text
            parsed_order: Parsed order with items
            
        Returns:
            SmartOrderSummary with resolved items and totals
        """
        # Prepare the user message with parsed items
        parsed_items_text = "\n".join([
            f"- {item.quantity} {item.unit} {item.name}"
            for item in parsed_order.items
        ])
        
        user_message = f"""Original order: "{customer_order}" Parsed items: {parsed_items_text}
Please resolve these items using the available tools and return a complete order summary."""

        messages = [
            {"role": "system", "content": ORDER_RESOLVER_PROMPT},
            {"role": "user", "content": user_message}
        ]
        
        # run the llm with tools until getting structured output
        while True:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tools,
                tool_choice="auto"
            )
            
            message = response.choices[0].message
            
            # if tool calls exists - execute them
            if message.tool_calls:
                messages.append(message)
                
                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    
                    result = self._execute_tool(tool_name, arguments)
                    
                    # add tool response to messages
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })
            else:
                # no more tool calls
                break
        
        # get structured output
        # TODO: think of maybe using a tool to calculate amounts instead
        final_response = self.client.beta.chat.completions.parse(
            model=self.model,
            messages=messages + [{
                "role": "user",
                "content": "Now provide the complete SmartOrderSummary in the required format."
            }],
            response_format=SmartOrderSummary
        )
        
        return final_response.choices[0].message.parsed
