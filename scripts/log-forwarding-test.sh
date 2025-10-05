#!/usr/bin/env bash
# Simple log forwarding test helper for Wazuh SIEM lab
# This script helps test log forwarding from remote endpoints to Wazuh manager

# Configuration
WAZUH_SERVER="10.0.0.1"
WAZUH_PORT="1514"
LOG_FILE="/var/log/auth.log"
TEST_MESSAGE="Wazuh SIEM Lab - Test log message"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Wazuh SIEM Lab - Log Forwarding Test${NC}"
echo "=========================================="

# Check if netcat is available
if ! command -v nc &> /dev/null; then
    echo -e "${RED}Error: netcat (nc) is not installed${NC}"
    echo "Install with: sudo apt install netcat"
    exit 1
fi

# Test 1: Basic connectivity test
echo -e "${YELLOW}Test 1: Basic connectivity to Wazuh server${NC}"
if nc -z $WAZUH_SERVER $WAZUH_PORT 2>/dev/null; then
    echo -e "${GREEN}✓ Connection to $WAZUH_SERVER:$WAZUH_PORT successful${NC}"
else
    echo -e "${RED}✗ Cannot connect to $WAZUH_SERVER:$WAZUH_PORT${NC}"
    echo "Check if Wazuh server is running and accessible"
    exit 1
fi

# Test 2: Send test message
echo -e "${YELLOW}Test 2: Sending test message${NC}"
echo "$TEST_MESSAGE" | nc -v $WAZUH_SERVER $WAZUH_PORT
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Test message sent successfully${NC}"
else
    echo -e "${RED}✗ Failed to send test message${NC}"
    exit 1
fi

# Test 3: Real-time log forwarding
echo -e "${YELLOW}Test 3: Real-time log forwarding test${NC}"
echo "Forwarding logs from $LOG_FILE to Wazuh server..."
echo "Press Ctrl+C to stop"
echo ""

if [ -f "$LOG_FILE" ]; then
    tail -f "$LOG_FILE" | nc -v $WAZUH_SERVER $WAZUH_PORT
else
    echo -e "${RED}✗ Log file $LOG_FILE not found${NC}"
    echo "Available log files:"
    ls -la /var/log/ | grep -E "\.(log|out)$"
fi

# Test 4: Wazuh agent status check
echo -e "${YELLOW}Test 4: Wazuh agent status${NC}"
if systemctl is-active --quiet wazuh-agent; then
    echo -e "${GREEN}✓ Wazuh agent is running${NC}"
    echo "Agent status:"
    sudo /var/ossec/bin/agent_control -l
else
    echo -e "${RED}✗ Wazuh agent is not running${NC}"
    echo "Start with: sudo systemctl start wazuh-agent"
fi

# Test 5: Network connectivity test
echo -e "${YELLOW}Test 5: Network connectivity test${NC}"
ping -c 3 $WAZUH_SERVER > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Network connectivity to Wazuh server is good${NC}"
else
    echo -e "${RED}✗ Network connectivity issues detected${NC}"
    echo "Check network configuration and firewall rules"
fi

echo ""
echo -e "${GREEN}Log forwarding test completed${NC}"
echo "Check Wazuh dashboard for received logs: https://$WAZUH_SERVER:5601"
echo "Default credentials: admin/admin"
