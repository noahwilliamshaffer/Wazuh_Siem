# Wazuh SIEM VPN Monitoring Lab

> **A comprehensive SIEM implementation demonstrating real-time VPN client monitoring, custom threat detection rules, and automated alerting via webhook integration**

## 🎯 Project Overview

This project demonstrates a production-ready Security Information and Event Management (SIEM) lab where **Wazuh** monitors **WireGuard VPN** connections in real-time, detecting specific client connections and automatically alerting through a custom webhook API. The infrastructure spans local VirtualBox VMs, AWS EC2 cloud resources, and hybrid network configurations.

### What I Built

I designed and implemented a complete SIEM monitoring solution that:

- **Monitors WireGuard VPN connections** across distributed infrastructure (local VMs + AWS EC2)
- **Detects specific client connections** (my phone) through custom Wazuh rules
- **Triggers real-time alerts** when monitored clients connect/disconnect
- **Processes alerts via custom webhook API** (Flask-based) running on the host laptop
- **Integrates Wazuh Monitor** with automated webhook notifications

---

## 🏗️ Lab Architecture

### Architecture Diagram

```mermaid
graph TB
    subgraph "Host Laptop - Windows 11"
        LAPTOP["🖥️ Host Laptop<br/>LAN: 10.0.0.26<br/>WG IP: 10.137.127.3"]
        WEBHOOK["🔌 Webhook Server<br/>Port 5002<br/>Flask API"]
        VBOX["📦 VirtualBox<br/>NAT Network"]
        LAPTOP --> WEBHOOK
        LAPTOP --> VBOX
    end
    
    subgraph "VirtualBox NAT Network (10.0.2.0/24)"
        WAZUH["🛡️ Wazuh VM<br/>Manager + Dashboard<br/>IP: 10.0.2.5"]
        WINVM["🪟 Windows Dev VM<br/>WG IP: 10.137.127.2<br/>Full Tunnel"]
        VBOX --> WAZUH
        VBOX --> WINVM
    end
    
    subgraph "AWS EC2 Cloud"
        EC2["☁️ EC2 Instance<br/>Ubuntu 24.04<br/>Public: 18.116.238.232<br/>Private: 172.31.39.216"]
        PIVPN["🔐 PiVPN/WireGuard<br/>VPN Server (wg0)"]
        PIHOLE["🌐 Pi-hole<br/>DNS: 10.137.127.1"]
        EC2 --> PIVPN
        EC2 --> PIHOLE
    end
    
    subgraph "Remote Clients"
        PHONE["📱 Phone<br/>Public IP: 69.142.4.65<br/>WG IP: 10.137.127.4<br/>Full Tunnel"]
    end
    
    PHONE -->|WireGuard VPN| EC2
    WINVM -->|WireGuard VPN| EC2
    LAPTOP -->|WireGuard VPN| EC2
    
    WAZUH -.->|Port Forward<br/>443, 1514, 1515, 56000| LAPTOP
    WAZUH -->|Monitor VPN Events| PIVPN
    WAZUH -->|Alert Trigger| WEBHOOK
    
    style LAPTOP fill:#4CAF50
    style WAZUH fill:#2196F3
    style EC2 fill:#FF9800
    style PHONE fill:#9C27B0
    style WEBHOOK fill:#F44336
```

### Network Topology

#### Host Environment
- **Laptop**: Windows 11
  - **LAN IP**: `10.0.0.26`
  - **WireGuard IP**: `10.137.127.3` (split tunneling)
  - Runs VirtualBox NAT network
  - Hosts webhook server on port `5002`

#### VirtualBox NAT Network
- **Network**: `10.0.2.0/24`
- **Wazuh VM**: `10.0.2.5`
  - Wazuh Manager + Dashboard
  - Exposed via port forwards: `443`, `1514`, `1515`, `56000`
- **Windows Dev VM**: 
  - WireGuard IP: `10.137.127.2` (full tunnel)
  - Member of VPN network `10.137.127.0/24`

#### AWS EC2 Infrastructure
- **Public IP**: `18.116.238.232`
- **Private IP**: `172.31.39.216`
- **OS**: Ubuntu 24.04
- **Services**:
  - PiVPN / WireGuard server (wg0 interface)
  - Pi-hole DNS (`10.137.127.1`)
- **Security**: Locked down to WireGuard UDP `51820` and SSH from home IP

#### Remote Clients

| Client | WireGuard IP | Tunnel Mode | Original IP | Purpose |
|--------|-------------|-------------|-------------|---------|
| **Noah-winvm** | `10.137.127.2` | Full Tunnel | - | Dev VM |
| **host** (Laptop) | `10.137.127.3` | Split Tunnel | `10.0.0.26` | Host machine |
| **phoneclassmate** (Phone) | `10.137.127.4` | Full Tunnel | `69.142.4.65` | **Monitored Client** |

---

## 📋 Infrastructure Setup

### 1. AWS EC2 Provisioning

**Steps**:
1. Launched Ubuntu 24.04 instance on AWS
2. Configured security groups:
   - Allow WireGuard UDP `51820` from anywhere
   - Restrict SSH to home IP only
3. Set up static public IP: `18.116.238.232`

### 2. PiVPN / WireGuard + Pi-hole Deployment

**Installation**:
```bash
# Install PiVPN (WireGuard mode)
curl -L https://install.pivpn.io | bash

# Install Pi-hole
curl -sSL https://install.pi-hole.net | bash
```

**Configuration**:
- WireGuard server interface: `wg0`
- VPN network: `10.137.127.0/24`
- Pi-hole DNS: `10.137.127.1` (used by all clients)
- DNS forwarding enabled to route client DNS through VPN

**Client Profile Creation**:
- `Noah-winvm` → `10.137.127.2/24` (Dev VM)
- `host` → `10.137.127.3/24` (Laptop)
- `phoneclassmate` → `10.137.127.4/24` (Phone - **monitored client**)

**Verification**:
```bash
# Check WireGuard status
sudo wg show

# Verify handshakes and traffic counters
sudo wg show wg0 dump
```

### 3. VirtualBox Network Configuration

**NAT Network Setup**:
- Created NAT network: `10.0.2.0/24`
- Imported Wazuh OVA → assigned IP `10.0.2.5`
- Added Windows Dev VM to same network

**Port Forwarding** (Host → Wazuh VM):
| Host Port | VM IP:Port | Service |
|-----------|------------|---------|
| `443` | `10.0.2.5:443` | HTTPS |
| `1514` | `10.0.2.5:1514` | Wazuh UDP |
| `1515` | `10.0.2.5:1515` | Wazuh TCP |
| `56000` | `10.0.2.5:5601` | Wazuh Dashboard |

---

## 🛡️ Wazuh Deployment & Agents

### Wazuh Manager Configuration

**Service Status**:
```bash
# Verify manager is healthy
sudo systemctl status wazuh-manager

# Check module health
sudo /var/ossec/bin/wazuh-control status

# Verify internet connectivity
ping -c 4 8.8.8.8
```

**Network Access**:
- Manager can reach internet for content updates
- Modules verified as active and healthy

### Wazuh Agent Deployment

**Agents Installed On**:
1. **Windows Dev VM** (monitors traffic through VPN tunnel)
2. **VPN Server (EC2)** (monitors WireGuard connections)
3. **Host laptop** (optional, for additional monitoring)

**Agent Registration**:
- All agents registered and visible in Wazuh Dashboard
- Correct IP addresses assigned
- Status: Active and communicating

**Agent Status Verification**:
```bash
# From Wazuh Manager
sudo /var/ossec/bin/agent_control -l

# Expected output includes:
# - Windows Dev VM agent
# - VPNServerAWS agent
# - Other registered agents
```

---

## 🔍 Custom VPN Monitoring Rules

### Rule Definition (`local_rules.xml`)

Created custom Wazuh rules to detect WireGuard tunnel connections for the monitored phone client.

**Rule Group**: `firewall`

**Rule 100001 - Client Initiates Connection**:
```xml
<group name="firewall">
  <rule id="100001" level="12">
    <if_sid>41080</if_sid>
    <match>srcip=10.137.127.4|srcip=69.142.4.65</match>
    <description>WireGuard client 'phone' initiated a new connection</description>
    <group>firewall,wireguard,vpn,</group>
  </rule>
  
  <rule id="100002" level="12">
    <if_sid>41080</if_sid>
    <match>dstip=10.137.127.4|dstip=69.142.4.65</match>
    <description>WireGuard client 'phone' received/established a connection</description>
    <group>firewall,wireguard,vpn,</group>
  </rule>
</group>
```

**Rule Details**:
- **Rule IDs**: `100001`, `100002`
- **Severity**: Level 12 (High)
- **Source IP Match**: `10.137.127.4` (VPN IP) OR `69.142.4.65` (original IP)
- **Base Rule**: Extends Wazuh rule `41080` (iptables/WireGuard logs)

### Rule Validation & Deployment

**Validation Steps**:
```bash
# Check XML syntax
sudo /var/ossec/bin/wazuh-logtest

# Verify rules loaded
sudo tail -f /var/ossec/logs/ossec.log | grep -i "rule\|error"

# Restart manager
sudo systemctl restart wazuh-manager

# Confirm no parsing errors
sudo systemctl status wazuh-manager
```

**Verification in Dashboard**:
- Navigate to **Discover** view
- Filter by `rule.id: 100001` or `rule.id: 100002`
- Confirmed rules trigger on phone connection events

---

## 🚨 Alerting & Webhook Integration

### Webhook API Implementation

**Flask Application** (`webhook.py`):
- **Host**: `0.0.0.0` (listens on all interfaces)
- **Port**: `5002`
- **Endpoints**:
  - `GET /health` - Health check
  - `POST /webhook` - Main alert endpoint

**Features**:
- Logs all incoming request headers
- Captures source IP addresses
- Parses JSON payload (single alerts or bulk Elastic-style)
- Handles malformed JSON gracefully
- Normalizes alert data into structured format

**Alert Data Extraction**:
- `rule_ids_found` - List of rule IDs from alerts
- `alerts` - Structured alert data:
  - Rule ID
  - Description
  - Severity
  - Agent name
  - Agent IP
  - Manager info
  - Timestamp
- `client_ip` - Extracted client IP addresses

### Wazuh Monitor Configuration

**Monitor Setup** (Wazuh Dashboard → Explore → Alerting):

**Index**: `alerts`  
**Time Field**: `@timestamp`  
**Metric**: `count(rule.id)` over 1-minute window  
**Interval**: Every 1 minute  
**Filter**: 
```json
{
  "query": {
    "bool": {
      "should": [
        { "term": { "rule.id": "100001" }},
        { "term": { "rule.id": "100002" }}
      ]
    }
  }
}
```

**Trigger Configuration**:
- **Name**: "Phone VPN connection monitor"
- **Severity**: Highest
- **Condition**: `count > 0` in last minute

**Action Configuration**:
- **Type**: Custom webhook
- **Method**: POST
- **URL**: `http://10.137.127.3:5002/webhook`
  - Uses laptop's WireGuard IP (ensures reachability from Wazuh VM)
  - Port `5002` for webhook service

---

## ✅ End-to-End Testing

### 1. Webhook Self-Tests

**Local Testing**:
```bash
# Test webhook endpoint
curl -X POST http://127.0.0.1:5002/webhook \
  -H "Content-Type: application/json" \
  -d '{"rule": {"id": "100001"}, "agent": {"name": "test"}}'

# Verify logs
tail -f webhook.log
```

**Expected Output**:
```
Received Wazuh webhook request from 127.0.0.1
Headers: {...}
Body: {...}
Parsed rule_ids_found: ['100001']
```

### 2. Functional Test with Wazuh

**Synthetic Alert Testing**:
- Used Wazuh's "Test" button for monitor/webhook
- Verified webhook receives alerts from Wazuh
- Confirmed alert data structure and parsing

**Verification**:
- ✅ Monitor runs every minute
- ✅ Trigger fires when matching rule IDs detected
- ✅ Webhook receives POST requests from Wazuh
- ✅ Logs show correct alert data

### 3. Real VPN Monitoring Test

**Test Scenario**:
1. Phone connects to WireGuard VPN:
   - From public IP: `69.142.4.65`
   - Through EC2 VPN gateway
   - Assigned VPN IP: `10.137.127.4`

2. WireGuard logs on EC2 update:
   ```bash
   sudo wg show wg0
   # Shows phoneclassmate peer with traffic counters
   ```

3. Wazuh ingests events:
   - EC2 agent forwards WireGuard/iptables logs
   - Rules `100001` or `100002` match
   - Alerts generated in Wazuh

4. Monitor fires:
   - Count of rule IDs detected > 0
   - Trigger activates
   - Webhook action executes

5. Webhook receives alert:
   - POST request to `http://10.137.127.3:5002/webhook`
   - Source IP from Wazuh VM
   - Structured alert data logged

**Observed Results**:
- ✅ WireGuard handshake successful
- ✅ Wazuh rules triggered correctly
- ✅ Monitor detected events within 1 minute
- ✅ Webhook received and processed alerts
- ✅ Logs show phone client (`10.137.127.4`) connection events

---

## 📸 Documentation & Screenshots

### Screenshots Captured

All screenshots saved in `analysis/screenshots/`:

1. **Wazuh Agents Page** (`agent-status.png`)
   - Shows registered agents: VPNServerAWS, NoahShaffer, etc.
   - Agent IP addresses and connection status

2. **Wazuh Dashboard** (`dashboard.png`)
   - Overview of alerts and events
   - Security posture visualization

3. **Rule Trigger** (`rule-trigger.png`)
   - Custom rules `100001`/`100002` in action
   - Alert details showing phone client detection

4. **Monitor/Trigger/Channel Configuration**
   - Monitor setup with filters
   - Trigger conditions
   - Webhook action configuration

5. **Webhook Terminal Logs**
   - Real-time alert processing
   - Structured alert data output

### Architecture Diagram

- Exported network diagram (`architecture-diagram.png`)
- Shows all components, IPs, and traffic flow
- Illustrates "no direct access" path between Wazuh VM and phone

---

## 🎓 Key Achievements

### Technical Skills Demonstrated

1. **SIEM Implementation**
   - Wazuh manager, indexer, and dashboard deployment
   - Custom rule development for threat detection
   - Agent deployment and management

2. **Network Security**
   - WireGuard VPN server/client configuration
   - Network segmentation and NAT networking
   - Hybrid cloud/local infrastructure

3. **Automation & Integration**
   - Webhook API development (Flask)
   - Wazuh Monitor/Alerting configuration
   - Real-time event processing

4. **Cloud Infrastructure**
   - AWS EC2 provisioning and security
   - PiVPN/Pi-hole integration
   - VPN gateway management

5. **DevOps Practices**
   - Infrastructure as Code concepts
   - Service configuration and validation
   - End-to-end testing procedures

### Project Highlights

- ✅ **Real-time Monitoring**: Detects VPN client connections within 1 minute
- ✅ **Custom Detection Rules**: Tailored Wazuh rules for specific use case
- ✅ **Automated Alerting**: Webhook integration for immediate notifications
- ✅ **Hybrid Architecture**: Seamless integration of local VMs and cloud resources
- ✅ **Production-Ready**: Includes error handling, logging, and validation

---

## 📚 Project Structure

```
wazuh/
├── README.md                    # This file - project overview
├── architecture-diagram.png     # Network architecture diagram
│
├── setup/                       # Infrastructure setup guides
│   ├── wazuh-installation.md   # Wazuh deployment steps
│   ├── wireguard-config.md     # WireGuard configuration
│   ├── system-logs-collection.md # Log collection setup
│   └── docker-compose.yml      # Docker deployment (optional)
│
├── scripts/                     # Automation scripts
│   ├── alert-webhook.py        # Flask webhook API
│   └── log-forwarding-test.sh  # Log forwarding validation
│
├── analysis/                    # Analysis and documentation
│   ├── alert-analysis-notes.md # Alert investigation notes
│   └── screenshots/            # Screenshot gallery
│       ├── agent-status.png
│       ├── dashboard.png
│       └── rule-trigger.png
│
└── findings/                    # Security findings
    ├── threat-detection-summary.md
    └── risk-recommendations.md
```

---

## 🚀 Quick Start

### Prerequisites

- AWS EC2 instance with Ubuntu 24.04
- VirtualBox with Wazuh OVA
- WireGuard client (phone, laptop, etc.)
- Python 3.x for webhook server

### Setup Steps

1. **Deploy VPN Server** (see `setup/wireguard-config.md`)
   ```bash
   # Install PiVPN/WireGuard on EC2
   curl -L https://install.pivpn.io | bash
   ```

2. **Deploy Wazuh** (see `setup/wazuh-installation.md`)
   ```bash
   # Import Wazuh OVA to VirtualBox
   # Configure port forwarding
   ```

3. **Configure Custom Rules**
   - Edit `/var/ossec/etc/rules/local_rules.xml`
   - Add rules `100001` and `100002`
   - Restart Wazuh manager

4. **Deploy Webhook API**
   ```bash
   python3 scripts/alert-webhook.py
   ```

5. **Configure Wazuh Monitor**
   - Dashboard → Alerting → Create Monitor
   - Set filter for rule IDs `100001`, `100002`
   - Configure webhook action

---

## 🔗 References

- [Wazuh Documentation](https://documentation.wazuh.com/)
- [WireGuard Documentation](https://www.wireguard.com/)
- [PiVPN Documentation](https://github.com/pivpn/pivpn)
- [Pi-hole Documentation](https://docs.pi-hole.net/)

---

## 📝 License

This project is for educational and demonstration purposes.

---

**Built by Noah Shaffer** | Demonstrating SIEM, VPN Security, and Cloud Infrastructure Skills
