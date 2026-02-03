"""Order parsing service using LLM."""

import os
from dotenv import load_dotenv
from openai import OpenAI
from models import ParsedOrder
from prompts.order_parser_prompt import FEW_SHOT_PARSER_PROMPT

# Load environment variables from .env file
load_dotenv()


class OrderParser:
    """Service for parsing natural language orders using LLM."""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini"):
        """
        Initialize the order parser.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: OpenAI model to use for parsing
        """
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.model = model
    
    def parse_order(self, customer_order: str) -> ParsedOrder:
        """
        Parse natural language order using LLM with structured output.
        
        Args:
            customer_order: Free-text order from customer
            
        Returns:
            ParsedOrder with extracted items, quantities, and units
        """
        completion = self.client.beta.chat.completions.parse(
            model=self.model,
            messages=[
                {"role": "system", "content": FEW_SHOT_PARSER_PROMPT},
                {"role": "user", "content": f"Parse this order: {customer_order}"}
            ],
            response_format=ParsedOrder
        )
        return completion.choices[0].message.parsed
