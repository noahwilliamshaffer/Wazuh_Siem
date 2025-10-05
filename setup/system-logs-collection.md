# System Logs Collection

## Overview

This document outlines the log collection strategy for the Wazuh SIEM lab, including agent installation, log sources, and normalization procedures.

## Log Sources

### Primary Log Sources

- **Authentication Logs**: `/var/log/auth.log`, `/var/log/secure`
- **System Logs**: `/var/log/syslog`, `/var/log/messages`
- **Application Logs**: `/var/log/apache2/`, `/var/log/nginx/`
- **Network Logs**: Firewall logs, network device logs
- **VPN Logs**: WireGuard connection logs
- **Wazuh Agent Logs**: Agent status and communication logs

## Agent Installation

### 1. Install Wazuh Agent

```bash
# Add Wazuh repository
curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH | sudo apt-key add -
echo "deb https://packages.wazuh.com/4.x/apt/ stable main" | sudo tee /etc/apt/sources.list.d/wazuh.list

# Install agent
sudo apt update
sudo apt install wazuh-agent
```

### 2. Agent Registration

```bash
# Register agent with manager
sudo /var/ossec/bin/agent-auth -m <agent_name> -A <agent_name> -P <password>

# Start agent
sudo systemctl start wazuh-agent
sudo systemctl enable wazuh-agent
```

## Log Collection Configuration

### 1. Agent Configuration

Edit `/var/ossec/etc/ossec.conf`:

```xml
<ossec_config>
  <client>
    <server-ip>10.0.0.1</server-ip>
    <config-profile>ubuntu, ubuntu20, ubuntu20.04</config-profile>
  </client>

  <localfile>
    <log_format>syslog</log_format>
    <location>/var/log/auth.log</location>
  </localfile>

  <localfile>
    <log_format>syslog</log_format>
    <location>/var/log/syslog</location>
  </localfile>

  <localfile>
    <log_format>syslog</log_format>
    <location>/var/log/apache2/access.log</location>
  </localfile>
</ossec_config>
```

### 2. Syslog Forwarding

Configure rsyslog for log forwarding:

```bash
# Edit rsyslog configuration
sudo nano /etc/rsyslog.conf

# Add forwarding rule
*.* @@10.0.0.1:1514
```

## Log Normalization

### 1. Custom Rules

Create custom rules for log normalization:

```xml
<!-- /var/ossec/etc/rules/custom_rules.xml -->
<group name="custom_rules">
  <rule id="100001" level="3">
    <if_sid>5710</if_sid>
    <description>SSH login attempt detected</description>
  </rule>
</group>
```

### 2. Log Parsing

Implement log parsing for specific formats:

```xml
<localfile>
  <log_format>apache</log_format>
  <location>/var/log/apache2/access.log</location>
</localfile>
```

## Monitoring and Validation

### 1. Agent Status

```bash
# Check agent status
sudo /var/ossec/bin/agent_control -l

# Check agent logs
sudo tail -f /var/ossec/logs/ossec.log
```

### 2. Log Forwarding Test

```bash
# Test log forwarding
echo "Test log message" | logger
tail -f /var/log/syslog
```

### 3. Wazuh Dashboard

- Access dashboard at `https://localhost:5601`
- Monitor agent status and log collection
- Review alerts and events

## Troubleshooting

### Common Issues

**Agent Connection:**
```bash
# Check agent connectivity
sudo /var/ossec/bin/agent_control -l

# Restart agent
sudo systemctl restart wazuh-agent
```

**Log Collection:**
```bash
# Check log files
sudo ls -la /var/log/

# Test log forwarding
sudo tail -f /var/log/auth.log
```

**Syslog Issues:**
```bash
# Check rsyslog status
sudo systemctl status rsyslog

# Restart rsyslog
sudo systemctl restart rsyslog
```

## Performance Optimization

- Implement log rotation
- Monitor disk space usage
- Configure log retention policies
- Optimize log parsing rules
- Regular log analysis and cleanup
