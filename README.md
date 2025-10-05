# Wazuh SIEM with WireGuard and Splunk Integration

## Overview

This project demonstrates a comprehensive Security Information and Event Management (SIEM) solution using Wazuh for log aggregation, threat detection, and incident response across a WireGuard VPN infrastructure. The lab simulates an enterprise environment where remote endpoints connect via VPN to a centralized Wazuh server, with log forwarding to Splunk for advanced analytics and correlation. The setup includes Nessus vulnerability scanning integration for enhanced security posture assessment.

## Architecture

![Architecture Diagram](architecture-diagram.png)

The architecture implements a distributed security monitoring solution where remote clients connect through WireGuard VPN tunnels to a centralized Wazuh manager. Logs are collected from various sources including system authentication, network events, and application logs, then processed through Wazuh's rule engine for threat detection before being forwarded to Splunk for advanced analytics.

```mermaid
graph TB
    A[Remote Endpoints] --> B[WireGuard VPN]
    B --> C[Wazuh Manager]
    C --> D[Wazuh Indexer]
    C --> E[Wazuh Dashboard]
    C --> F[Splunk]
    G[Nessus Scanner] --> C
    H[System Logs] --> C
    I[Network Logs] --> C
```

## Components

| Component | Description |
|-----------|-------------|
| **Wazuh Server** | Central SIEM platform for log collection, analysis, and alerting |
| **WireGuard** | VPN solution for secure remote connectivity and log transmission |
| **Splunk** | Advanced analytics platform for log correlation and visualization |
| **Nessus** | Vulnerability scanner integrated for security posture assessment |

## Setup

- [Wazuh Installation Guide](setup/wazuh-installation.md)
- [WireGuard Configuration](setup/wireguard-config.md)
- [System Logs Collection](setup/system-logs-collection.md)
- [Docker Compose Setup](setup/docker-compose.yml)

## Example Outputs

![Wazuh Dashboard](analysis/screenshots/dashboard.png)
*Wazuh Security Dashboard showing real-time alerts and agent status*

![Rule Trigger](analysis/screenshots/rule-trigger.png)
*Example of triggered security rules and alert details*

![Agent Status](analysis/screenshots/agent-status.png)
*Agent connectivity and health monitoring across VPN infrastructure*

## Results

- **Threat Detection**: Successfully detected simulated SSH brute-force attempts using Wazuh rule 5710
- **Log Volume**: Processed and forwarded 3,000+ syslog events per day via VPN connections
- **False Positive Reduction**: Implemented ruleset tuning and log normalization to reduce noise
- **VPN Monitoring**: Established comprehensive monitoring of WireGuard tunnel health and traffic patterns
- **Vulnerability Integration**: Correlated Nessus scan results with Wazuh alerts for enhanced threat context

## Analysis & Incident Notes

- [Alert Analysis Notes](analysis/alert-analysis-notes.md)
- [Incident Report](analysis/incident-report-1.pdf)

## Findings & Recommendations

- [Threat Detection Summary](findings/threat-detection-summary.md)
- [Risk Recommendations](findings/risk-recommendations.md)

## Future Work

- **Automation**: Implement webhook-based alerting for real-time incident response
- **Rule Development**: Create custom Sigma rules for advanced threat detection
- **Enrichment**: Integrate threat intelligence feeds for enhanced context
- **AI Integration**: Deploy machine learning models for anomaly detection
- **Compliance**: Implement automated compliance reporting and audit trails

## Repository Status

This lab environment was built on Ubuntu 20.04 LTS with Wazuh 4.3.10, WireGuard, and Splunk Enterprise. The setup can be reproduced using the provided configuration files and documentation.

### Quick Start

1. Review the setup documentation in the `setup/` directory
2. Configure WireGuard VPN connections
3. Deploy Wazuh agents on remote endpoints
4. Configure log forwarding to Splunk
5. Implement custom rules and dashboards

---

*This project demonstrates practical SIEM implementation skills including log collection, threat detection, VPN security monitoring, and integration with enterprise security tools.*
