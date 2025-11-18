# Webhook Integration for Wazuh Alerts

## Overview

This document describes the webhook integration between Wazuh Monitor and a custom Flask API for real-time alert processing. The webhook receives alerts when monitored VPN client connections are detected.

## Architecture

### Components

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│  Wazuh Monitor  │────────▶│  Wazuh Alerting  │────────▶│  Flask Webhook  │
│                 │         │     System       │         │   (Port 5002)   │
└─────────────────┘         └──────────────────┘         └─────────────────┘
                                      │                           │
                                      │                           ▼
                                      │                   ┌─────────────────┐
                                      │                   │  Alert Logs     │
                                      │                   │  Processing     │
                                      │                   └─────────────────┘
                                      │
                            ┌─────────▼─────────┐
                            │  Custom Rules     │
                            │  100001, 100002   │
                            └───────────────────┘
```

## Webhook API Implementation

### Flask Application Structure

The webhook API is implemented as a Flask application running on the host laptop.

**Key Features**:
- Listens on `0.0.0.0:5002` (all interfaces)
- Handles POST requests from Wazuh
- Processes single alerts and bulk Elastic-style payloads
- Logs all incoming requests for debugging
- Normalizes alert data into structured format

### Endpoints

#### GET /health

**Purpose**: Health check endpoint

**Request**:
```bash
curl http://10.137.127.3:5002/health
```

**Response**:
```json
{
  "status": "healthy",
  "service": "wazuh-webhook",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### POST /webhook

**Purpose**: Main endpoint for Wazuh alert delivery

**Request Headers**:
```
Content-Type: application/json
User-Agent: Wazuh-Alerting/1.0
```

**Request Body Format** (Single Alert):
```json
{
  "rule": {
    "id": "100001",
    "description": "WireGuard client 'phone' initiated a new connection",
    "level": 12
  },
  "agent": {
    "name": "VPNServerAWS",
    "id": "001",
    "ip": "172.31.39.216"
  },
  "manager": {
    "name": "wazuh-manager"
  },
  "@timestamp": "2024-01-15T10:30:00.000Z",
  "location": "/var/ossec/logs/alerts/alerts.json"
}
```

**Request Body Format** (Bulk Elastic-style):
```json
{
  "hits": {
    "hits": [
      {
        "_source": {
          "rule": {
            "id": "100001",
            "description": "WireGuard client 'phone' initiated a new connection"
          },
          "agent": {
            "name": "VPNServerAWS",
            "ip": "172.31.39.216"
          },
          "@timestamp": "2024-01-15T10:30:00.000Z"
        }
      }
    ]
  }
}
```

**Response**:
```json
{
  "status": "received",
  "rule_ids_found": ["100001"],
  "alerts_processed": 1,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Alert Processing

**Data Extraction**:
- **rule_ids_found**: List of rule IDs from alerts
- **alerts**: Structured alert data containing:
  - Rule ID
  - Description
  - Severity level
  - Agent name and IP
  - Manager information
  - Timestamp
- **client_ip**: Extracted client IP addresses (from agent or alert data)

**Logging**:
- All incoming requests logged with:
  - Source IP address
  - Request headers
  - Request body (raw JSON)
  - Processing results
  - Timestamps

## Wazuh Monitor Configuration

### Step 1: Create Monitor

**Navigation**: Wazuh Dashboard → Explore → Alerting → Monitors → Create Monitor

**Configuration**:
- **Name**: `Phone VPN Connection Monitor`
- **Index**: `alerts`
- **Time Field**: `@timestamp`
- **Metric**: `count(rule.id)` over 1-minute time range
- **Interval**: Every 1 minute
- **Filter**:
  ```json
  {
    "query": {
      "bool": {
        "should": [
          {
            "term": {
              "rule.id": "100001"
            }
          },
          {
            "term": {
              "rule.id": "100002"
            }
          }
        ]
      }
    }
  }
  ```

### Step 2: Create Trigger

**Trigger Configuration**:
- **Name**: `Phone VPN Connection Detected`
- **Severity**: Highest
- **Condition**: `count > 0` in the last minute
- **Threshold**: `0` (fires on any detection)

**Condition Details**:
```
WHEN count(rule.id) OVER 1 MINUTE > 0
FOR THE LAST 1 MINUTE
```

### Step 3: Create Action (Webhook)

**Action Configuration**:
- **Type**: Custom webhook
- **Name**: `Send Alert to Webhook API`
- **Method**: POST
- **URL**: `http://10.137.127.3:5002/webhook`
  - Uses laptop's WireGuard IP (`10.137.127.3`)
  - Ensures reachability from Wazuh VM via VPN
  - Port `5002` for webhook service

**Headers**:
```json
{
  "Content-Type": "application/json"
}
```

**Body** (Optional customization):
```json
{
  "alert": "{{alert}}",
  "trigger": "{{trigger}}",
  "monitor": "{{monitor}}"
}
```

**Timeout**: 10 seconds  
**Retry**: 3 attempts

### Step 4: Link Trigger and Action

**Association**:
- Attach trigger to monitor
- Link action to trigger
- Enable action execution

## Network Configuration

### Port Forwarding

**From Wazuh VM to Host**:
- Wazuh VM (`10.0.2.5`) must reach host laptop's webhook
- Via VirtualBox port forwarding or VPN network
- Target: `10.137.127.3:5002` (host's WireGuard IP)

### Firewall Rules

**On Host Laptop**:
```bash
# Allow webhook traffic on port 5002
# Windows Firewall or equivalent
```

**On Wazuh VM**:
```bash
# Ensure outbound HTTP connections allowed
sudo ufw allow out 5002/tcp
```

### Connectivity Test

**From Wazuh VM**:
```bash
# Test webhook connectivity
curl -X GET http://10.137.127.3:5002/health

# Expected: {"status": "healthy", ...}
```

**From Host**:
```bash
# Test webhook locally
curl -X GET http://127.0.0.1:5002/health
```

## Testing

### 1. Local Webhook Test

**Test Script**:
```bash
curl -X POST http://127.0.0.1:5002/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "rule": {
      "id": "100001",
      "description": "WireGuard client phone initiated connection"
    },
    "agent": {
      "name": "VPNServerAWS",
      "ip": "172.31.39.216"
    },
    "@timestamp": "2024-01-15T10:30:00Z"
  }'
```

**Expected Output** (in webhook logs):
```
Received Wazuh webhook request from 127.0.0.1
Headers: {'Content-Type': 'application/json', ...}
Body: {...}
Parsed rule_ids_found: ['100001']
Processed alerts: 1
```

### 2. Wazuh Monitor Test

**Test from Dashboard**:
1. Navigate to Monitor → Test button
2. Wazuh sends test payload to webhook
3. Verify webhook receives and processes request
4. Check webhook logs for test event

### 3. End-to-End Test

**Test Scenario**:
1. Phone connects to WireGuard VPN
2. Wazuh detects connection (rules 100001/100002)
3. Monitor counts rule matches
4. Trigger fires when count > 0
5. Action sends POST to webhook
6. Webhook receives and processes alert
7. Verify logs show phone connection event

**Verification**:
```bash
# Check webhook logs
tail -f webhook.log

# Expected output:
# Received POST from 10.0.2.5 (Wazuh VM)
# Rule IDs found: ['100001']
# Client IP: 10.137.127.4
# Alert processed successfully
```

## Troubleshooting

### Webhook Not Receiving Alerts

**Common Causes**:
1. **Network Connectivity**: Wazuh VM can't reach host laptop
   - Solution: Verify port forwarding/VPN connectivity
   - Test: `curl http://10.137.127.3:5002/health`

2. **Webhook Not Running**: Flask app not started
   - Solution: Start webhook server
   - Command: `python3 scripts/alert-webhook.py`

3. **Monitor Not Firing**: Trigger condition not met
   - Solution: Verify filter matches rule IDs
   - Check: Monitor test button works

4. **Action Not Executed**: Action not linked to trigger
   - Solution: Verify action is enabled and linked
   - Check: Action execution logs in Wazuh

### Webhook Receiving Invalid Data

**Common Issues**:
1. **Malformed JSON**: Request body not valid JSON
   - Solution: Check Wazuh action body template
   - Fix: Ensure proper JSON formatting

2. **Missing Fields**: Expected fields not present
   - Solution: Make webhook handle missing fields gracefully
   - Fix: Add default values in processing logic

3. **Unexpected Format**: Different payload structure
   - Solution: Handle both single and bulk formats
   - Fix: Implement flexible parsing

### Performance Issues

**Optimization**:
1. **Logging**: Reduce verbose logging in production
2. **Timeouts**: Adjust timeout values appropriately
3. **Retries**: Configure retry logic for failures
4. **Queue**: Consider message queue for high volume

## Security Considerations

### Authentication

**Current Implementation**: None (internal network)

**Production Recommendations**:
- API key authentication
- Basic authentication
- OAuth2/JWT tokens
- Mutual TLS (mTLS)

**Example**:
```python
# Add API key check
API_KEY = os.getenv('WEBHOOK_API_KEY')

@app.route('/webhook', methods=['POST'])
def webhook():
    api_key = request.headers.get('X-API-Key')
    if api_key != API_KEY:
        return jsonify({'error': 'Unauthorized'}), 401
    # ... process request
```

### Encryption

**Current**: HTTP (internal VPN network)

**Production**: HTTPS/TLS recommended

**Implementation**:
```python
# Use Flask with SSL
app.run(host='0.0.0.0', port=5002, ssl_context=('cert.pem', 'key.pem'))
```

### Rate Limiting

**Recommendation**: Implement rate limiting

**Example**:
```python
from flask_limiter import Limiter

limiter = Limiter(app, key_func=lambda: request.remote_addr)

@app.route('/webhook', methods=['POST'])
@limiter.limit("100 per minute")
def webhook():
    # ... process request
```

## Monitoring Webhook Health

### Health Checks

**Regular Monitoring**:
```bash
# Cron job to check webhook health
*/5 * * * * curl -f http://127.0.0.1:5002/health || echo "Webhook down" | mail -s "Alert" admin@example.com
```

### Log Monitoring

**Watch for Errors**:
```bash
# Monitor webhook logs
tail -f webhook.log | grep -i "error\|exception\|failed"
```

### Metrics

**Track Metrics**:
- Request count
- Processing time
- Error rate
- Success rate

## Future Enhancements

1. **Database Storage**: Store alerts in database
2. **Notification Channels**: SMS, Email, Slack integration
3. **Alert Correlation**: Multi-alert correlation
4. **Machine Learning**: Anomaly detection
5. **Dashboard**: Web UI for alert visualization
6. **API Expansion**: RESTful API for alert querying

