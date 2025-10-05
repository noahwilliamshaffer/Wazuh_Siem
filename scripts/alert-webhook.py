#!/usr/bin/env python3
"""
Wazuh SIEM Lab - Alert Webhook Integration
This script demonstrates webhook-based alerting for Wazuh SIEM lab
"""

import json
import requests
import os
import sys
import logging
from datetime import datetime
from typing import Dict, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class WazuhWebhookAlert:
    """Webhook alert handler for Wazuh SIEM lab"""
    
    def __init__(self, webhook_url: str = None):
        self.webhook_url = webhook_url or os.getenv("WEBHOOK_URL", "")
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'Wazuh-SIEM-Lab/1.0'
        })
    
    def send_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Send alert to webhook endpoint"""
        try:
            if not self.webhook_url:
                logger.warning("No webhook URL configured. Set WEBHOOK_URL environment variable.")
                return False
            
            # Prepare payload
            payload = {
                "timestamp": datetime.now().isoformat(),
                "source": "wazuh-siem-lab",
                "alert": alert_data,
                "severity": alert_data.get("severity", "medium"),
                "rule_id": alert_data.get("rule_id", "unknown"),
                "description": alert_data.get("description", "Wazuh alert triggered")
            }
            
            # Send webhook request
            response = self.session.post(
                self.webhook_url,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info(f"Alert sent successfully: {alert_data.get('rule_id', 'unknown')}")
                return True
            else:
                logger.error(f"Failed to send alert: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Webhook request failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return False
    
    def format_alert(self, rule_id: str, description: str, severity: str = "medium") -> Dict[str, Any]:
        """Format alert data for webhook"""
        return {
            "rule_id": rule_id,
            "description": description,
            "severity": severity,
            "timestamp": datetime.now().isoformat(),
            "source_ip": "10.0.0.1",
            "agent_name": "wazuh-manager"
        }

def main():
    """Main function for command-line usage"""
    webhook_url = os.getenv("WEBHOOK_URL", "")
    
    if not webhook_url:
        print("Wazuh SIEM Lab - Alert Webhook Test")
        print("===================================")
        print("Usage: python3 alert-webhook.py")
        print("Set WEBHOOK_URL environment variable:")
        print("export WEBHOOK_URL='https://your-webhook-endpoint.com/alerts'")
        print("")
        print("Example alerts:")
        print("1. SSH brute force attempt")
        print("2. VPN connection anomaly")
        print("3. File integrity violation")
        return
    
    # Initialize webhook handler
    webhook = WazuhWebhookAlert(webhook_url)
    
    # Example alerts for testing
    test_alerts = [
        {
            "rule_id": "5710",
            "description": "SSH brute force attempt detected from 192.168.1.100",
            "severity": "high"
        },
        {
            "rule_id": "5711", 
            "description": "VPN connection anomaly detected at unusual time",
            "severity": "medium"
        },
        {
            "rule_id": "5712",
            "description": "Critical system file /etc/passwd modified",
            "severity": "critical"
        }
    ]
    
    print("Sending test alerts to webhook...")
    
    for alert in test_alerts:
        success = webhook.send_alert(alert)
        if success:
            print(f"✓ Alert {alert['rule_id']} sent successfully")
        else:
            print(f"✗ Failed to send alert {alert['rule_id']}")
    
    print("\nWebhook test completed!")

if __name__ == "__main__":
    main()
