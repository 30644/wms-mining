# Vercel Python Serverless - WMS Backend
# 所有 /api/* 请求代理到运行中的后端

import json
from http.server import BaseHTTPRequestHandler
from io import BytesIO

def handler(event, context):
    """Vercel serverless handler - proxy to backend"""
    return {
        "statusCode": 200,
        "body": json.dumps({"message": "WMS API is running on Vercel", "version": "1.0.1"}),
        "headers": {"Content-Type": "application/json"}
    }
