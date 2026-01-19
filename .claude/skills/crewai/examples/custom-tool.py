"""
Custom Tools Example
====================

This example demonstrates three ways to create custom tools in CrewAI:
1. @tool decorator - Simple, stateless tools
2. BaseTool class - Complex tools with state and validation
3. StructuredTool - Middle ground with schema validation

Run: python custom-tool.py
"""

from crewai import Agent, Task, Crew, Process
from crewai.tools import tool, BaseTool, StructuredTool
from pydantic import BaseModel, Field
from typing import Type, Optional
import json

# =============================================================================
# METHOD 1: @tool Decorator (Simple, Stateless)
# =============================================================================

@tool("Calculator")
def calculator(expression: str) -> str:
    """
    Evaluate a mathematical expression safely.

    Use this tool when you need to perform mathematical calculations.
    Supports basic operations: +, -, *, /, and parentheses.

    Args:
        expression: Mathematical expression to evaluate (e.g., "2 + 2", "(10 * 5) / 2")

    Returns:
        The result of the calculation as a string
    """
    try:
        # Sanitize: only allow safe characters
        allowed = set("0123456789+-*/.()")
        cleaned = expression.replace(" ", "")

        if not all(c in allowed for c in cleaned):
            return "Error: Expression contains invalid characters. Only numbers and +-*/() are allowed."

        result = eval(cleaned)
        return f"Result: {result}"
    except ZeroDivisionError:
        return "Error: Division by zero is not allowed."
    except Exception as e:
        return f"Error: Could not evaluate expression - {str(e)}"


@tool("Word Counter")
def word_counter(text: str) -> str:
    """
    Count words, characters, and sentences in text.

    Use this tool to analyze text length and structure.

    Args:
        text: The text to analyze

    Returns:
        Analysis with word count, character count, and sentence count
    """
    words = len(text.split())
    characters = len(text)
    sentences = text.count('.') + text.count('!') + text.count('?')

    return f"""Text Analysis:
- Words: {words}
- Characters: {characters}
- Sentences: {sentences}
- Average words per sentence: {words / max(sentences, 1):.1f}"""


# =============================================================================
# METHOD 2: BaseTool Class (Complex, Stateful)
# =============================================================================

class WeatherInput(BaseModel):
    """Input schema for Weather Lookup tool."""
    city: str = Field(..., description="Name of the city to get weather for")
    units: str = Field(
        default="celsius",
        description="Temperature units: 'celsius' or 'fahrenheit'"
    )

class WeatherLookupTool(BaseTool):
    """
    Tool for looking up weather information.

    In production, this would connect to a real weather API.
    This example uses mock data for demonstration.
    """
    name: str = "Weather Lookup"
    description: str = """
    Get current weather information for any city.
    Use this when you need to know the current weather conditions,
    temperature, humidity, or forecast for a location.
    """
    args_schema: Type[BaseModel] = WeatherInput

    # Stateful: can store API key, cache, etc.
    api_key: Optional[str] = None
    cache: dict = {}

    def __init__(self, api_key: Optional[str] = None):
        super().__init__()
        self.api_key = api_key
        self.cache = {}

    def _run(self, city: str, units: str = "celsius") -> str:
        """Execute the weather lookup."""
        # Check cache first
        cache_key = f"{city}:{units}"
        if cache_key in self.cache:
            return f"(Cached) {self.cache[cache_key]}"

        # Mock weather data - replace with real API call
        mock_data = {
            "new york": {"temp_c": 22, "condition": "Partly cloudy", "humidity": 65},
            "london": {"temp_c": 15, "condition": "Rainy", "humidity": 80},
            "tokyo": {"temp_c": 28, "condition": "Sunny", "humidity": 55},
            "default": {"temp_c": 20, "condition": "Clear", "humidity": 60}
        }

        data = mock_data.get(city.lower(), mock_data["default"])

        # Convert temperature if needed
        if units.lower() == "fahrenheit":
            temp = (data["temp_c"] * 9/5) + 32
            temp_unit = "°F"
        else:
            temp = data["temp_c"]
            temp_unit = "°C"

        result = f"""Weather in {city}:
- Temperature: {temp}{temp_unit}
- Condition: {data['condition']}
- Humidity: {data['humidity']}%"""

        # Cache the result
        self.cache[cache_key] = result
        return result


class DatabaseQueryInput(BaseModel):
    """Input schema for Database Query tool."""
    query: str = Field(..., description="SQL SELECT query to execute")
    limit: int = Field(default=10, description="Maximum rows to return")

class DatabaseQueryTool(BaseTool):
    """
    Tool for querying a database.

    Demonstrates input validation and security checks.
    """
    name: str = "Database Query"
    description: str = """
    Execute SQL queries against the database.
    Only SELECT queries are allowed for safety.
    Use this when you need to retrieve data from the database.
    """
    args_schema: Type[BaseModel] = DatabaseQueryInput

    def _run(self, query: str, limit: int = 10) -> str:
        """Execute the database query."""
        # Security: Only allow SELECT
        query_upper = query.upper().strip()
        if not query_upper.startswith("SELECT"):
            return "Error: Only SELECT queries are allowed."

        # Check for dangerous keywords
        dangerous = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE"]
        for keyword in dangerous:
            if keyword in query_upper:
                return f"Error: {keyword} operations are not allowed."

        # Mock query execution - replace with real database connection
        mock_results = [
            {"id": 1, "name": "Product A", "price": 29.99},
            {"id": 2, "name": "Product B", "price": 49.99},
            {"id": 3, "name": "Product C", "price": 19.99},
        ]

        return f"Query Results (limit {limit}):\n{json.dumps(mock_results[:limit], indent=2)}"


# =============================================================================
# METHOD 3: StructuredTool (Functional + Schema)
# =============================================================================

class CurrencyConvertInput(BaseModel):
    """Input schema for currency conversion."""
    amount: float = Field(..., description="Amount to convert")
    from_currency: str = Field(..., description="Source currency code (e.g., USD)")
    to_currency: str = Field(..., description="Target currency code (e.g., EUR)")

def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert between currencies using mock exchange rates."""
    # Mock exchange rates (base USD)
    rates = {
        "USD": 1.0,
        "EUR": 0.85,
        "GBP": 0.73,
        "JPY": 110.0,
        "BRL": 5.0,
    }

    from_curr = from_currency.upper()
    to_curr = to_currency.upper()

    if from_curr not in rates:
        return f"Error: Unknown currency {from_curr}"
    if to_curr not in rates:
        return f"Error: Unknown currency {to_curr}"

    # Convert to USD, then to target
    in_usd = amount / rates[from_curr]
    result = in_usd * rates[to_curr]

    return f"{amount} {from_curr} = {result:.2f} {to_curr}"

currency_converter = StructuredTool.from_function(
    func=convert_currency,
    name="Currency Converter",
    description="""
    Convert amounts between different currencies.
    Supports: USD, EUR, GBP, JPY, BRL.
    Use this when you need to convert monetary values between currencies.
    """,
    args_schema=CurrencyConvertInput
)


# =============================================================================
# Using Custom Tools in Agents
# =============================================================================

# Create agent with multiple custom tools
assistant = Agent(
    role="General Assistant",
    goal="Help users with calculations, weather, and data queries",
    backstory="""You are a helpful assistant with access to various tools.
    You use the right tool for each task: calculator for math, weather lookup
    for weather questions, database queries for data, and currency converter
    for money conversions.""",
    tools=[
        calculator,
        word_counter,
        WeatherLookupTool(api_key="mock_key"),
        DatabaseQueryTool(),
        currency_converter
    ],
    verbose=True
)

# Create a task that uses multiple tools
analysis_task = Task(
    description="""
    Help with the following requests:

    1. Calculate 15% tip on a $85 dinner bill
    2. What's the weather like in Tokyo?
    3. Convert 100 USD to EUR
    4. How many words are in this sentence: "The quick brown fox jumps over the lazy dog"

    Use the appropriate tool for each request and compile the results.
    """,
    expected_output="""
    A formatted response answering each request:
    1. Tip calculation result
    2. Current Tokyo weather
    3. Currency conversion result
    4. Word count analysis
    """,
    agent=assistant
)

# Create crew
crew = Crew(
    agents=[assistant],
    tasks=[analysis_task],
    process=Process.sequential,
    verbose=True
)

# --- Execution ---

if __name__ == "__main__":
    # Run the crew
    result = crew.kickoff()

    print("\n" + "="*60)
    print("RESULTS:")
    print("="*60)
    print(result.raw)

    # Demonstrate tools directly
    print("\n" + "="*60)
    print("DIRECT TOOL USAGE:")
    print("="*60)

    print("\n1. Calculator:")
    print(calculator.run("(100 + 50) * 0.15"))

    print("\n2. Weather:")
    weather = WeatherLookupTool()
    print(weather.run(city="London", units="celsius"))

    print("\n3. Currency:")
    print(currency_converter.run(amount=100, from_currency="USD", to_currency="BRL"))

    print("\n4. Word Counter:")
    print(word_counter.run("The quick brown fox jumps over the lazy dog"))
