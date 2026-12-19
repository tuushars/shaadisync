import json
from solver import solve

def lambda_handler(event, context):
    try:
        payload = json.loads(event.get("body") or "{}")
        result = solve(payload)
        code = 200
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        result, code = {"error":str(e)}, 400
    return {"statusCode":code,"headers":{"Content-Type":"application/json","Access-Control-Allow-Origin":"*"},"body":json.dumps(result)}
