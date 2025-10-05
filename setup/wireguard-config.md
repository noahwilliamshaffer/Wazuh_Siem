# WireGuard Configuration

## Overview

WireGuard provides secure VPN connectivity for remote endpoints to connect to the Wazuh SIEM infrastructure. This configuration ensures encrypted log transmission and secure remote monitoring capabilities.

## Server Configuration

### 1. Install WireGuard

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install wireguard

# Generate server keys
cd /etc/wireguard
sudo wg genkey | sudo tee privatekey | sudo wg pubkey > publickey
```

### 2. Server Configuration File

Create `/etc/wireguard/wg0.conf`:

```ini
[Interface]
PrivateKey = <SERVER_PRIVATE_KEY>
Address = 10.0.0.1/24
ListenPort = 51820
PostUp = iptables -A FORWARD -i %i -j ACCEPT; iptables -A FORWARD -o %i -j ACCEPT; iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
PostDown = iptables -D FORWARD -i %i -j ACCEPT; iptables -D FORWARD -o %i -j ACCEPT; iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE

# Client 1 - Remote Endpoint
[Peer]
PublicKey = <CLIENT1_PUBLIC_KEY>
AllowedIPs = 10.0.0.2/32

# Client 2 - Remote Endpoint  
[Peer]
PublicKey = <CLIENT2_PUBLIC_KEY>
AllowedIPs = 10.0.0.3/32

# Client 3 - Remote Endpoint
[Peer]
PublicKey = <CLIENT3_PUBLIC_KEY>
AllowedIPs = 10.0.0.4/32
```

### 3. Enable IP Forwarding

```bash
# Enable IP forwarding
echo 'net.ipv4.ip_forward = 1' | sudo tee -a /etc/sysctl.conf
sudo sysctl -p

# Start WireGuard
sudo systemctl enable wg-quick@wg0
sudo systemctl start wg-quick@wg0
```

## Client Configuration

### 1. Client Setup

```bash
# Install WireGuard on client
sudo apt install wireguard

# Generate client keys
cd /etc/wireguard
sudo wg genkey | sudo tee privatekey | sudo wg pubkey > publickey
```

### 2. Client Configuration File

Create `/etc/wireguard/wg0.conf` on client:

```ini
[Interface]
PrivateKey = <CLIENT_PRIVATE_KEY>
Address = 10.0.0.2/24
DNS = 8.8.8.8

[Peer]
PublicKey = <SERVER_PUBLIC_KEY>
Endpoint = <SERVER_IP>:51820
AllowedIPs = 10.0.0.0/24
PersistentKeepalive = 25
```

### 3. Start Client Connection

```bash
# Start WireGuard client
sudo systemctl enable wg-quick@wg0
sudo systemctl start wg-quick@wg0
```

## Log Forwarding Configuration

### 1. Configure Syslog Forwarding

On client systems, configure syslog to forward to Wazuh server:

```bash
# Edit rsyslog configuration
sudo nano /etc/rsyslog.conf

# Add forwarding rule
*.* @@10.0.0.1:1514
```

### 2. Wazuh Agent Configuration

Ensure Wazuh agents are configured to communicate with the manager:

```xml
<!-- /var/ossec/etc/ossec.conf on agent -->
<ossec_config>
  <client>
    <server-ip>10.0.0.1</server-ip>
    <config-profile>ubuntu, ubuntu20, ubuntu20.04</config-profile>
    <notify_time>10</notify_time>
    <time-reconnect>60</time-reconnect>
    <auto_restart>yes</auto_restart>
    <crypto_method>aes</crypto_method>
  </client>
</ossec_config>
```

## Validation Commands

### Server Validation

```bash
# Check WireGuard status
sudo wg show

# Check interface status
ip addr show wg0

# Test connectivity
ping 10.0.0.2
```

### Client Validation

```bash
# Check connection status
sudo wg show

# Test connectivity to server
ping 10.0.0.1

# Test log forwarding
logger "Test message from client"
```

### Log Forwarding Test

```bash
# Test syslog forwarding
tail -f /var/log/auth.log | nc -v 10.0.0.1 1514

# Check Wazuh agent status
sudo /var/ossec/bin/agent_control -l
```

## Security Considerations

### Firewall Configuration

```bash
# Allow WireGuard traffic
sudo ufw allow 51820/udp

# Allow Wazuh traffic
sudo ufw allow 1514/udp
sudo ufw allow 1515/tcp

# Enable firewall
sudo ufw enable
```

### Key Management

- Store private keys securely
- Use strong, unique keys for each client
- Regularly rotate keys in production
- Implement proper key distribution mechanisms

### Network Security

- Use strong encryption (ChaCha20-Poly1305)
- Implement proper routing rules
- Monitor for unauthorized connections
- Regular security audits

## Troubleshooting

### Common Issues

**Connection Problems:**
```bash
# Check WireGuard status
sudo systemctl status wg-quick@wg0

# Check logs
sudo journalctl -u wg-quick@wg0 -f

# Restart service
sudo systemctl restart wg-quick@wg0
```

**Log Forwarding Issues:**
```bash
# Check rsyslog status
sudo systemctl status rsyslog

# Test log forwarding
echo "test" | logger
tail -f /var/log/syslog
```

**Agent Communication:**
```bash
# Check agent connectivity
sudo /var/ossec/bin/agent_control -l

# Restart agent
sudo systemctl restart wazuh-agent
```

## Monitoring

### VPN Health Monitoring

```bash
# Monitor WireGuard connections
watch -n 5 'sudo wg show'

# Check bandwidth usage
sudo wg show wg0 transfer

# Monitor connection stability
ping -c 10 10.0.0.1
```

### Log Forwarding Monitoring

```bash
# Monitor syslog forwarding
sudo tail -f /var/log/syslog | grep "wazuh"

# Check Wazuh agent logs
sudo tail -f /var/ossec/logs/ossec.log
```

## Performance Optimization

- Use persistent keepalive for stable connections
- Implement proper MTU settings
- Monitor bandwidth usage
- Regular connection health checks
- Implement failover mechanisms for critical connections
