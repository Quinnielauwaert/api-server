from functools import wraps
from flask import request, jsonify
import os

# In production, store this in a database with user plans
API_KEYS = {
    # Format: "api_key": {"plan": "basic|intermediate|expert", "user_id": "..."}
    # These would come from your database
    os.getenv("DEMO_BASIC_KEY", "demo_basic_key"): {"plan": "basic", "user_id": "demo_user_1"},
    os.getenv("DEMO_INTERMEDIATE_KEY", "demo_intermediate_key"): {"plan": "intermediate", "user_id": "demo_user_2"},
    os.getenv("DEMO_EXPERT_KEY", "demo_expert_key"): {"plan": "expert", "user_id": "demo_user_3"},
}

PLAN_LIMITS = {
    "basic": "30 per minute",
    "intermediate": "100 per minute", 
    "expert": "500 per minute",
}

def get_user_from_api_key():
    """Extract user info from API key in request header"""
    api_key = request.headers.get("X-API-Key")
    if not api_key:
        return None
    return API_KEYS.get(api_key)

def require_api_key(f):
    """Decorator to require valid API key"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_user_from_api_key()
        if not user:
            return jsonify({"error": "Invalid or missing API key"}), 401
        
        # Attach user info to request context
        request.user = user
        return f(*args, **kwargs)
    return decorated_function
