import functools
import httpx
from datetime import datetime
import uuid

class GuardrailException(Exception):
    """
    Raised when the Action Guardrail blocks or pauses an action.
    """
    def __init__(self, decision: str, message: str, matched_rules: list):
        self.decision = decision
        self.message = message
        self.matched_rules = matched_rules
        super().__init__(f"Guardrail intercepted action with outcome '{decision}': {message}")


def guardrail_tool(tool: str = None, user: str = "agent_user", endpoint: str = "http://localhost:8000/evaluate", dry_run: bool = False):
    """
    Decorator to wrap any Python function representing an agent tool action.
    Automatically evaluates the action against the Action Guardrail REST API.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Use explicit tool name if provided, otherwise derive from function name
            tool_name = tool if tool else func.__name__.replace("_", ".")
            
            # Extract arguments
            parameters = kwargs.copy()
            # If positional arguments are passed, map them
            if args:
                parameters["_args"] = list(args)

            payload = {
                "tool": tool_name,
                "user": user,
                "parameters": parameters,
                "reason": f"Automated SDK evaluation of {tool_name}",
                "request_id": f"sdk-{uuid.uuid4().hex[:8]}",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "dry_run": dry_run
            }

            try:
                # Synchronous POST evaluation check
                with httpx.Client() as client:
                    response = client.post(endpoint, json=payload, timeout=5.0)
                    
                if response.status_code != 200:
                    # Fail open or closed. Let's fail open but issue warning
                    print(f"Warning: Guardrail service returned status {response.status_code}. Bypassing evaluation.")
                    return func(*args, **kwargs)

                data = response.json()
                decision = data.get("decision", "ALLOW")

                if decision in ["ALLOW", "LOG_ALLOW"]:
                    # Proceed with tool execution
                    return func(*args, **kwargs)
                else:
                    # Intercept and block tool execution
                    raise GuardrailException(
                        decision=decision,
                        message=data.get("message", "Interception by policy"),
                        matched_rules=data.get("matched_rules", [])
                    )
            except httpx.RequestError as e:
                raise RuntimeError(f"Action Guardrail is unreachable: {str(e)}")

        return wrapper
    return decorator
