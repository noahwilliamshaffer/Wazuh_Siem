#!/usr/bin/env python3
"""
Wazuh SIEM Lab - Webhook Server
Flask webhook API server that receives alerts from Wazuh Monitor
Listens on 0.0.0.0:5002 for incoming POST requests
"""

from flask import Flask, request, jsonify
import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('webhook.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

def extract_rule_ids(payload: Dict[str, Any]) -> List[str]:
    """Extract rule IDs from various payload formats"""
    rule_ids = []
    
    # Handle single alert format
    if 'rule' in payload and 'id' in payload['rule']:
        rule_ids.append(str(payload['rule']['id']))
    
    # Handle bulk Elastic-style format
    if 'hits' in payload and 'hits' in payload['hits']:
        for hit in payload['hits']['hits']:
            source = hit.get('_source', {})
            rule = source.get('rule', {})
            if 'id' in rule:
                rule_ids.append(str(rule['id']))
    
    # Handle monitor/trigger format
    if 'alert' in payload:
        alert = payload['alert']
        if isinstance(alert, dict):
            rule = alert.get('rule', {})
            if 'id' in rule:
                rule_ids.append(str(rule['id']))
    
    return list(set(rule_ids))  # Remove duplicates

def extract_client_ip(payload: Dict[str, Any]) -> Optional[str]:
    """Extract client IP from alert payload"""
    # Try agent IP first
    if 'agent' in payload and 'ip' in payload['agent']:
        return payload['agent']['ip']
    
    # Try source IP
    if 'source' in payload and 'ip' in payload['source']:
        return payload['source']['ip']
    
    # Try in bulk format
    if 'hits' in payload and 'hits' in payload['hits']:
        for hit in payload['hits']['hits']:
            source = hit.get('_source', {})
            agent = source.get('agent', {})
            if 'ip' in agent:
                return agent['ip']
    
    return None

def normalize_alert(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize alert data into structured format"""
    alert_data = {
        'timestamp': datetime.now().isoformat(),
        'rule_ids': extract_rule_ids(payload),
        'client_ip': extract_client_ip(payload),
        'agent_name': None,
        'agent_ip': None,
        'description': None,
        'severity': None,
        'manager': None
    }
    
    # Extract agent information
    if 'agent' in payload:
        agent = payload['agent']
        alert_data['agent_name'] = agent.get('name')
        alert_data['agent_ip'] = agent.get('ip')
    
    # Extract rule information
    if 'rule' in payload:
        rule = payload['rule']
        alert_data['description'] = rule.get('description')
        alert_data['severity'] = rule.get('level')
    
    # Extract manager information
    if 'manager' in payload:
        alert_data['manager'] = payload['manager'].get('name')
    
    # Handle bulk format
    if 'hits' in payload and 'hits' in payload['hits']:
        hits = payload['hits']['hits']
        if hits:
            source = hits[0].get('_source', {})
            if 'agent' in source:
                alert_data['agent_name'] = source['agent'].get('name')
                alert_data['agent_ip'] = source['agent'].get('ip')
            if 'rule' in source:
                alert_data['description'] = source['rule'].get('description')
                alert_data['severity'] = source['rule'].get('level')
    
    return alert_data

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'wazuh-webhook',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/webhook', methods=['POST'])
def webhook():
    """Main webhook endpoint for Wazuh alerts"""
    try:
        # Log incoming request
        client_ip = request.remote_addr
        logger.info(f"Received Wazuh webhook request from {client_ip}")
        logger.info(f"Headers: {dict(request.headers)}")
        
        # Parse request body
        try:
            payload = request.get_json(force=True)
        except Exception as e:
            logger.error(f"Failed to parse JSON: {e}")
            logger.info(f"Raw body: {request.data.decode('utf-8', errors='ignore')}")
            return jsonify({
                'status': 'error',
                'message': 'Invalid JSON payload',
                'error': str(e)
            }), 400
        
        # Log raw payload
        logger.info(f"Body: {json.dumps(payload, indent=2)}")
        
        # Handle empty or malformed payloads gracefully
        if not payload:
            logger.warning("Received empty payload")
            return jsonify({
                'status': 'received',
                'message': 'Empty payload received',
                'rule_ids_found': [],
                'alerts_processed': 0
            }), 200
        
        # Normalize alert data
        normalized_alert = normalize_alert(payload)
        rule_ids_found = normalized_alert['rule_ids']
        client_ip = normalized_alert['client_ip']
        
        # Log processed alert
        logger.info(f"Processed alert - Rule IDs: {rule_ids_found}")
        if client_ip:
            logger.info(f"Client IP: {client_ip}")
        if normalized_alert['agent_name']:
            logger.info(f"Agent: {normalized_alert['agent_name']} ({normalized_alert['agent_ip']})")
        if normalized_alert['description']:
            logger.info(f"Description: {normalized_alert['description']}")
        
        # Count alerts processed
        alerts_processed = 1
        if 'hits' in payload and 'hits' in payload['hits']:
            alerts_processed = len(payload['hits']['hits'])
        
        # Return success response
        return jsonify({
            'status': 'received',
            'rule_ids_found': rule_ids_found,
            'alerts_processed': alerts_processed,
            'client_ip': client_ip,
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Error processing webhook: {e}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': 'Internal server error',
            'error': str(e)
        }), 500

@app.route('/webhook', methods=['GET'])
def webhook_get():
    """GET method for webhook endpoint (for testing)"""
    return jsonify({
        'message': 'Wazuh Webhook Server',
        'endpoint': '/webhook',
        'method': 'POST',
        'status': 'active'
    }), 200

if __name__ == '__main__':
    host = '0.0.0.0'
    port = 5002
    
    logger.info(f"Starting Wazuh Webhook Server on {host}:{port}")
    logger.info(f"Health check: http://{host}:{port}/health")
    logger.info(f"Webhook endpoint: http://{host}:{port}/webhook")
    
    app.run(host=host, port=port, debug=False)

