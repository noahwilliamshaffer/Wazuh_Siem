# Custom Wazuh Rules for VPN Client Monitoring

## Overview

This document describes the custom Wazuh rules created to monitor specific WireGuard VPN client connections, specifically detecting when a monitored phone client connects through the EC2-hosted VPN gateway.

## Rule Configuration

### File Location

Rules are defined in `/var/ossec/etc/rules/local_rules.xml` on the Wazuh Manager.

### Rule Group

All custom rules are placed in the `firewall` group for organization and easy identification.

## Custom Rules

### Rule 100001: Client Initiates Connection

**Purpose**: Detects when the monitored phone client initiates a new VPN connection.

**Rule Definition**:
```xml
<group name="firewall">
  <rule id="100001" level="12">
    <if_sid>41080</if_sid>
    <match>srcip=10.137.127.4|srcip=69.142.4.65</match>
    <description>WireGuard client 'phone' initiated a new connection</description>
    <group>firewall,wireguard,vpn,</group>
    <options>no_full_log</options>
  </rule>
</group>
```

**Parameters**:
- **Rule ID**: `100001`
- **Severity Level**: `12` (High/Critical)
- **Base Rule**: Extends Wazuh built-in rule `41080` (iptables/WireGuard logs)
- **Source IP Match**: 
  - `10.137.127.4` - Phone's VPN-assigned IP
  - `69.142.4.65` - Phone's original public IP (for correlation)
- **Description**: Clear identification of the event
- **Groups**: Categorized under firewall, wireguard, and vpn groups

**Triggers When**:
- WireGuard connection logs show source IP matching phone client
- iptables logs capture connection from phone's VPN IP or original IP
- EC2 agent forwards WireGuard/network logs containing phone connection events

### Rule 100002: Client Receives/Establishes Connection

**Purpose**: Detects when the monitored phone client receives or establishes a VPN connection.

**Rule Definition**:
```xml
  <rule id="100002" level="12">
    <if_sid>41080</if_sid>
    <match>dstip=10.137.127.4|dstip=69.142.4.65</match>
    <description>WireGuard client 'phone' received/established a connection</description>
    <group>firewall,wireguard,vpn,</group>
    <options>no_full_log</options>
  </rule>
</group>
```

**Parameters**:
- **Rule ID**: `100002`
- **Severity Level**: `12` (High/Critical)
- **Base Rule**: Extends Wazuh built-in rule `41080`
- **Destination IP Match**: 
  - `10.137.127.4` - Phone's VPN-assigned IP
  - `69.142.4.65` - Phone's original public IP
- **Description**: Identifies connection establishment events
- **Groups**: Same categorization as rule 100001

**Triggers When**:
- Destination IP in logs matches phone client
- Connection handshake completes for phone client
- Traffic routed to phone's VPN IP address

## Rule Installation

### 1. Create Local Rules File

```bash
# Edit local rules file
sudo nano /var/ossec/etc/rules/local_rules.xml
```

### 2. Add Rule Definitions

Paste the complete rule group definition:

```xml
<group name="firewall">
  <rule id="100001" level="12">
    <if_sid>41080</if_sid>
    <match>srcip=10.137.127.4|srcip=69.142.4.65</match>
    <description>WireGuard client 'phone' initiated a new connection</description>
    <group>firewall,wireguard,vpn,</group>
    <options>no_full_log</options>
  </rule>
  
  <rule id="100002" level="12">
    <if_sid>41080</if_sid>
    <match>dstip=10.137.127.4|dstip=69.142.4.65</match>
    <description>WireGuard client 'phone' received/established a connection</description>
    <group>firewall,wireguard,vpn,</group>
    <options>no_full_log</options>
  </rule>
</group>
```

### 3. Validate Rules

```bash
# Test rule syntax with wazuh-logtest
sudo /var/ossec/bin/wazuh-logtest

# Example test log:
# Dec 15 10:30:45 wireguard wg0: Connection from 10.137.127.4 established
```

### 4. Check for Errors

```bash
# Monitor Wazuh logs for rule parsing errors
sudo tail -f /var/ossec/logs/ossec.log | grep -i "rule\|error\|local_rules"

# Should see: "No problem loading rule group 'firewall'"
# Should NOT see: "ERROR" or "invalid" messages
```

### 5. Restart Wazuh Manager

```bash
# Restart manager to load new rules
sudo systemctl restart wazuh-manager

# Verify manager started successfully
sudo systemctl status wazuh-manager

# Check for any startup errors
sudo journalctl -u wazuh-manager -n 50
```

## Rule Verification

### 1. Dashboard Verification

**Navigate to Wazuh Dashboard**:
1. Open Dashboard → Discover view
2. Add filter: `rule.id: 100001` OR `rule.id: 100002`
3. Trigger a phone VPN connection
4. Verify alerts appear with correct rule IDs

### 2. Log Verification

```bash
# Check Wazuh alerts log
sudo tail -f /var/ossec/logs/alerts/alerts.json | grep "100001\|100002"

# Check for rule matches
sudo tail -f /var/ossec/logs/ossec.log | grep "100001\|100002"
```

### 3. Test Connection

**Trigger Phone Connection**:
1. Connect phone to WireGuard VPN
2. Verify connection on EC2: `sudo wg show wg0`
3. Check Wazuh Dashboard for alerts
4. Verify rule IDs `100001` or `100002` appear

## Rule Tuning

### Adjusting IP Addresses

If phone IP addresses change, update the match patterns:

```xml
<!-- Update source IPs -->
<match>srcip=NEW_VPN_IP|srcip=NEW_PUBLIC_IP</match>

<!-- Update destination IPs -->
<match>dstip=NEW_VPN_IP|dstip=NEW_PUBLIC_IP</match>
```

### Severity Level Adjustment

Adjust severity based on monitoring needs:

- **Level 12**: Critical/High (current)
- **Level 10-11**: High
- **Level 5-9**: Medium
- **Level 1-4**: Low/Info

```xml
<rule id="100001" level="10">  <!-- Changed from 12 to 10 -->
```

### Adding Additional Conditions

You can add more conditions to refine detection:

```xml
<rule id="100001" level="12">
  <if_sid>41080</if_sid>
  <match>srcip=10.137.127.4|srcip=69.142.4.65</match>
  <time>9 am - 5 pm</time>  <!-- Only during business hours -->
  <description>WireGuard client 'phone' initiated a new connection</description>
  <group>firewall,wireguard,vpn,</group>
</rule>
```

## Troubleshooting

### Rules Not Loading

**Problem**: Rules don't appear in Wazuh Dashboard

**Solutions**:
```bash
# Check XML syntax
sudo /var/ossec/bin/wazuh-logtest

# Verify file permissions
ls -la /var/ossec/etc/rules/local_rules.xml

# Check Wazuh logs for errors
sudo grep -i "error\|invalid" /var/ossec/logs/ossec.log
```

### Rules Not Triggering

**Problem**: Rules don't trigger on phone connections

**Solutions**:
1. Verify phone IP addresses are correct
2. Check if EC2 agent is forwarding logs
3. Verify base rule `41080` exists and is active
4. Test with `wazuh-logtest` using sample log entries

### False Positives

**Problem**: Rules trigger on non-phone connections

**Solutions**:
1. Refine IP match patterns (be more specific)
2. Add additional match conditions
3. Adjust rule severity level
4. Review log sources to understand what's matching

## Best Practices

1. **Backup Original Rules**: Always backup before modifying
   ```bash
   sudo cp /var/ossec/etc/rules/local_rules.xml /var/ossec/etc/rules/local_rules.xml.bak
   ```

2. **Test in Staging**: Test rules in non-production first

3. **Document Changes**: Keep notes on rule modifications

4. **Monitor Performance**: Watch for rule performance impact

5. **Regular Review**: Periodically review and tune rules

## Integration with Wazuh Monitor

These rules are specifically designed to work with Wazuh Monitor:

- **Monitor Filter**: `rule.id == 100001 OR rule.id == 100002`
- **Metric**: Count of rule matches per minute
- **Trigger**: When count > 0
- **Action**: Webhook to custom API

See `setup/webhook-integration.md` for Monitor configuration details.

