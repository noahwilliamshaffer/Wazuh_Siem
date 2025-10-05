# Wazuh Installation Guide

## System Requirements

- **Operating System**: Ubuntu 20.04 LTS
- **Memory**: Minimum 4GB RAM (8GB recommended)
- **Storage**: 50GB+ available disk space
- **Network**: Ports 1514 (UDP), 1515 (TCP), 55000 (TCP) open

## Installation Steps

### 1. System Preparation

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install required dependencies
sudo apt install -y curl apt-transport-https lsb-release gnupg
```

### 2. Wazuh Repository Setup

```bash
# Add Wazuh repository
curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH | sudo apt-key add -
echo "deb https://packages.wazuh.com/4.x/apt/ stable main" | sudo tee /etc/apt/sources.list.d/wazuh.list

# Update package list
sudo apt update
```

### 3. Wazuh Manager Installation

```bash
# Install Wazuh manager
sudo apt install wazuh-manager

# Start and enable Wazuh manager
sudo systemctl start wazuh-manager
sudo systemctl enable wazuh-manager

# Check status
sudo systemctl status wazuh-manager
```

### 4. Wazuh Indexer Installation

```bash
# Install Wazuh indexer
sudo apt install wazuh-indexer

# Start and enable Wazuh indexer
sudo systemctl start wazuh-indexer
sudo systemctl enable wazuh-indexer

# Check status
sudo systemctl status wazuh-indexer
```

### 5. Wazuh Dashboard Installation

```bash
# Install Wazuh dashboard
sudo apt install wazuh-dashboard

# Start and enable Wazuh dashboard
sudo systemctl start wazuh-dashboard
sudo systemctl enable wazuh-dashboard

# Check status
sudo systemctl status wazuh-dashboard
```

## Configuration

### Manager Configuration

Edit `/var/ossec/etc/ossec.conf`:

```xml
<ossec_config>
  <global>
    <jsonout_output>yes</jsonout_output>
    <alerts_log>yes</alerts_log>
    <logall>no</logall>
    <logall_json>no</logall_json>
    <email_notification>no</email_notification>
    <smtp_server>localhost</smtp_server>
    <email_from>wazuh@example.com</email_from>
    <email_to>admin@example.com</email_to>
    <hostname>wazuh-manager</hostname>
    <email_maxperhour>12</email_maxperhour>
    <email_log_source>alerts.log</email_log_source>
    <agents_disconnection_time>10m</agents_disconnection_time>
    <agents_disconnection_alert_time>0</agents_disconnection_alert_time>
  </global>

  <alerts>
    <log_alert_level>3</log_alert_level>
    <email_alert_level>12</email_alert_level>
  </alerts>

  <remote>
    <connection>secure</connection>
    <port>1514</port>
    <protocol>udp</protocol>
    <queue_size>131072</queue_size>
  </remote>

  <auth>
    <disabled>no</disabled>
    <port>1515</port>
    <use_source_ip>yes</use_source_ip>
    <purge>yes</purge>
    <use_password>no</use_password>
    <ciphers>HIGH:!ADH:!EXP:!MD5:!RC4:!3DES:!CAMELLIA:@STRENGTH</ciphers>
    <ssl_agent_ca></ssl_agent_ca>
    <ssl_verify_host>no</ssl_verify_host>
    <ssl_manager_cert></ssl_manager_cert>
    <ssl_manager_key></ssl_manager_key>
    <ssl_auto_negotiate>no</ssl_auto_negotiate>
  </auth>
</ossec_config>
```

### Agent Enrollment

```bash
# Generate agent enrollment key
sudo /var/ossec/bin/agent_auth -m <agent_name>

# Install agent on remote systems
curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH | sudo apt-key add -
echo "deb https://packages.wazuh.com/4.x/apt/ stable main" | sudo tee /etc/apt/sources.list.d/wazuh.list
sudo apt update
sudo apt install wazuh-agent

# Configure agent
sudo /var/ossec/bin/agent-auth -m <agent_name> -A <agent_name> -P <password>
```

## Troubleshooting

### Common Issues

**Agent Connection Problems:**
```bash
# Check agent status
sudo /var/ossec/bin/agent_control -l

# Restart agent
sudo systemctl restart wazuh-agent

# Check logs
sudo tail -f /var/ossec/logs/ossec.log
```

**Indexer Issues:**
```bash
# Check indexer logs
sudo journalctl -u wazuh-indexer -f

# Restart indexer
sudo systemctl restart wazuh-indexer
```

**Dashboard Access Issues:**
```bash
# Check dashboard status
sudo systemctl status wazuh-dashboard

# Verify port 5601 is open
sudo netstat -tlnp | grep 5601
```

### Port Configuration

Ensure the following ports are open:
- **1514/UDP**: Agent communication
- **1515/TCP**: Agent enrollment
- **55000/TCP**: Wazuh API
- **5601/TCP**: Wazuh Dashboard
- **9200/TCP**: Wazuh Indexer

### Log Locations

- **Manager Logs**: `/var/ossec/logs/`
- **Agent Logs**: `/var/ossec/logs/`
- **Indexer Logs**: `/var/log/wazuh-indexer/`
- **Dashboard Logs**: `/var/log/wazuh-dashboard/`

## Verification

```bash
# Check all services
sudo systemctl status wazuh-manager wazuh-indexer wazuh-dashboard

# Test API connectivity
curl -k -u admin:admin https://localhost:55000

# Access dashboard
# Navigate to https://localhost:5601
# Default credentials: admin/admin
```

## Security Considerations

- Change default passwords immediately
- Configure SSL/TLS certificates for production
- Implement proper firewall rules
- Regular security updates and patches
- Monitor for unauthorized access attempts
