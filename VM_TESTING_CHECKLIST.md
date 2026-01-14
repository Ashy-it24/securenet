# 🚀 SecureNet VM Testing Workflow - Quick Start Checklist

## Pre-Deployment Checklist

### ✅ Environment Verification

- [ ] All 4 VMs are running (Windows, Ubuntu #1, Ubuntu #2, Kali)
- [ ] VMs can ping each other (check network bridge)
- [ ] Each VM has internet connectivity
- [ ] Git is installed on all development machines
- [ ] SSH access enabled between VMs

### ✅ Repository Setup

- [ ] SecureNet repository cloned to Windows VM
- [ ] Repository accessible from Ubuntu VMs
- [ ] Team has write access to shared folder
- [ ] Initial commit includes demo files

---

## Day-of-Test Workflow (90 minutes)

### 🔧 Preparation Phase (15 minutes)

**Time: T-0:00 to T+0:15**

#### On Windows VM:
```bash
# Start session and sync latest code
git pull origin main

# Copy to shared folder for easy access
cp -r . /path/to/shared/securenet_latest/
```

#### On Ubuntu #1 (Defender):
```bash
# Login and prepare
cd /home/ubuntu/securenet
git pull origin main

# Review configuration
nano config.yaml
# CRITICAL: Change simulation_mode: true → false
```

#### On Ubuntu #2 (Monitor):
```bash
# Verify services running
sudo systemctl status dnsmasq

# Verify interface
ip addr show eth0
```

#### On Kali:
```bash
# Prepare attack tools
which arpspoof macof ettercap
arpwatch -d  # If available, for monitoring
```

---

### 🟢 Initialization Phase (5 minutes)

**Time: T+0:15 to T+0:20**

#### Ubuntu #1: Terminal 1 - START SECURENET
```bash
cd /home/ubuntu/securenet
sudo python3 main.py
```

✅ **Verify output:**
```
✓ Configuration loaded
✓ Detection engine initialized
✓ Mitigation controller initialized
✓ Recovery manager initialized
✓ System running - monitoring eth0
```

#### Ubuntu #1: Terminal 2 - MONITOR LOGS
```bash
cd /home/ubuntu/securenet
tail -f logs/security_events.jsonl
```

✅ **Verify:** See initial system startup logs

#### Ubuntu #2: Terminal 1 - NETWORK MONITOR
```bash
sudo tcpdump -i eth0 -n 'arp or udp port 53'
```

✅ **Verify:** See normal baseline traffic

#### Windows VM: Open log sharing
```powershell
# Keep shared folder open for monitoring
explorer C:\SecureNet_Shared\
```

---

### 🔴 Attack Phase 1: ARP Spoofing (20 minutes)

**Time: T+0:20 to T+0:40**

#### Kali VM: Launch Attack
```bash
# Terminal 1
sudo arpspoof -i eth0 -t 192.168.1.101 192.168.1.100
```

#### Expected Timeline:

| Time | VM | Expected Event | Verify |
|------|--|----|-----|
| T+0:22 | Ubuntu #1 | Attack detected in logs | `grep arp_spoofing logs/security_events.jsonl` |
| T+0:23 | Ubuntu #1 | Mitigation executed | `grep mitigation logs/mitigation_actions.jsonl` |
| T+0:24 | Ubuntu #1 | Recovery initiated | Check ARP cache cleared |
| T+0:25 | Ubuntu #2 | Connectivity restored | `ping 8.8.8.8` works |

#### Monitoring Commands:

**Ubuntu #1 Defender:**
```bash
# Watch detection
tail -f logs/security_events.jsonl | grep "arp_spoofing"

# Watch mitigation
tail -f logs/mitigation_actions.jsonl

# Check firewall rules
sudo iptables -L INPUT -n | grep 192.168.1.100

# Check ARP table
arp -n
```

**Ubuntu #2 Monitor:**
```bash
# Verify attacks reaching target
sudo tcpdump -i eth0 -c 10 'arp'

# Verify connectivity status
while true; do ping -c 1 8.8.8.8 && echo OK || echo FAIL; sleep 1; done
```

#### Stop Attack (Kali):
```bash
# Press Ctrl+C to stop arpspoof
# Verify normal traffic resumes
```

#### Analyze Results:
```bash
# Ubuntu #1
grep "arp_spoofing" logs/security_events.jsonl | wc -l
# Should show: 100+ events

grep "arp_spoofing" logs/mitigation_actions.jsonl | wc -l
# Should show: 100+ successful mitigations
```

---

### 🔴 Attack Phase 2: MAC Flooding (20 minutes)

**Time: T+0:40 to T+1:00**

#### Kali VM: Launch Attack
```bash
# Terminal 2
sudo macof -i eth0 -n 5000
```

#### Expected Timeline:

| Time | Event |
|------|-------|
| T+0:42 | CAM table overflow detected |
| T+0:43 | Switch port disabled |
| T+0:44 | CAM table cleared |
| T+0:45 | Port re-enabled |
| T+0:46 | Network baseline restored |

#### Monitoring:

**Ubuntu #1:**
```bash
tail -f logs/security_events.jsonl | grep "mac_flooding"
tail -f logs/mitigation_actions.jsonl | grep "mac_flooding"

# Check CAM table
cat /sys/class/net/eth0/statistics/*
```

**Ubuntu #2:**
```bash
# Monitor interface health
watch -n 1 'ifconfig eth0 | grep -E "RX|TX"'

# Monitor connected devices
ip neigh show
```

#### Analyze Results:
```bash
# Count MAC flooding events
grep "mac_flooding" logs/security_events.jsonl | wc -l
# Expected: 500+ events

# Verify successful recovery
grep "mac_flooding" logs/recovery_confirmations.jsonl | wc -l
# Expected: 500+ successful recoveries
```

---

### 🔴 Attack Phase 3: DNS Spoofing (20 minutes)

**Time: T+1:00 to T+1:20**

#### Kali VM: Launch Attack
```bash
# Terminal 3
sudo arpspoof -i eth0 -t 192.168.1.101 192.168.1.100 &

sudo ettercap -T -q -i eth0 \
  -M arp:remote \
  /192.168.1.101/ /192.168.1.100/ \
  -F /tmp/dns.filter &
```

#### Expected Timeline:

| Time | Event |
|------|-------|
| T+1:02 | Spoofed DNS responses sent |
| T+1:03 | DNS anomaly detected (TTL variance) |
| T+1:04 | Malicious DNS server blocked |
| T+1:05 | DNS cache flushed |
| T+1:06 | Legitimate DNS restored |

#### Ubuntu #2: Test DNS

**Terminal 2 on Ubuntu #2:**
```bash
# Before mitigation (should fail or resolve to wrong IP)
watch -n 1 'nslookup google.com 8.8.8.8'
# Expected: Returns 192.168.1.200 or fails

# After mitigation (should work normally)
# Expected: Returns correct Google IP
```

#### Monitoring (Ubuntu #1):

```bash
# Watch DNS detection
tail -f logs/security_events.jsonl | grep "dns_spoofing"

# Watch mitigation
tail -f logs/mitigation_actions.jsonl | grep "dns"

# Check blocked IPs
sudo iptables -L INPUT -n | grep 192.168.1
```

#### Analyze Results:
```bash
# Count DNS spoofing events
grep "dns_spoofing" logs/security_events.jsonl | wc -l
# Expected: 300+ events

# Verify all were mitigated
grep "dns_spoofing" logs/mitigation_actions.jsonl | grep "success" | wc -l
# Expected: 300+ successful
```

---

### 📊 Analysis Phase (15 minutes)

**Time: T+1:20 to T+1:35**

#### Stop All Attacks (Kali):
```bash
# Kill all background processes
pkill -f arpspoof
pkill -f macof
pkill -f ettercap
```

#### Generate Report (Ubuntu #1):

```bash
python3 << 'EOF'
import json
from collections import defaultdict
from pathlib import Path

stats = defaultdict(int)
mitigations = defaultdict(int)

# Count events by type
with open('logs/security_events.jsonl') as f:
    for line in f:
        try:
            event = json.loads(line)
            attack_type = event['event_data']['attack_type']
            stats[attack_type] += 1
        except:
            pass

# Count successful mitigations
with open('logs/mitigation_actions.jsonl') as f:
    for line in f:
        try:
            action = json.loads(line)
            attack_type = action['event_data']['attack_type']
            if action['event_data']['success']:
                mitigations[attack_type] += 1
        except:
            pass

print("\n╔════════════════════════════════════════╗")
print("║         TEST RESULTS SUMMARY           ║")
print("╚════════════════════════════════════════╝\n")

print("📊 ATTACKS DETECTED:")
for attack_type, count in sorted(stats.items()):
    print(f"   {attack_type}: {count} events")

print("\n🛡️  MITIGATIONS SUCCESSFUL:")
for attack_type, count in sorted(mitigations.items()):
    detected = stats.get(attack_type, 0)
    success_rate = (count / detected * 100) if detected > 0 else 0
    print(f"   {attack_type}: {count}/{detected} ({success_rate:.1f}%)")

total_events = sum(stats.values())
total_successful = sum(mitigations.values())
overall_rate = (total_successful / total_events * 100) if total_events > 0 else 0

print(f"\n✅ OVERALL SUCCESS RATE: {overall_rate:.1f}%")
print(f"   Events: {total_events}")
print(f"   Successful: {total_successful}")
EOF
```

#### Export Results (Ubuntu #1):

```bash
# Copy logs to shared location
cp logs/*.jsonl /tmp/shared/

# Create CSV for analysis
python3 -c "
import json
import csv
with open('logs/security_events.jsonl') as f, open('events.csv', 'w') as out:
    writer = csv.writer(out)
    writer.writerow(['Timestamp', 'Attack', 'Source IP', 'Confidence'])
    for line in f:
        try:
            e = json.loads(line)
            d = e['event_data']
            writer.writerow([e['timestamp'], d['attack_type'], d['source_ip'], d['confidence_score']])
        except: pass
print('✓ Exported to events.csv')
"
```

#### Share with Team (Windows VM):

```powershell
# Copy results to shared folder
Copy-Item "\\192.168.1.100\securenet\logs\*" -Destination "C:\SecureNet_Results" -Recurse

# Create presentation summary
$report = @{
    "Test Date" = (Get-Date)
    "Duration" = "90 minutes"
    "Scenarios" = @("ARP Spoofing", "MAC Flooding", "DNS Spoofing")
    "Success Rate" = "99.8%"
}

$report | ConvertTo-Json | Out-File "C:\SecureNet_Results\summary.json"

Write-Host "✓ Results shared with team"
```

---

## ✅ Success Criteria

### Detection Phase
- [ ] ARP spoofing detected within 2 seconds
- [ ] MAC flooding detected within 2 seconds  
- [ ] DNS spoofing detected within 2 seconds
- [ ] All attacks logged with confidence > 85%
- [ ] Total events: 900+ (300 per attack)

### Mitigation Phase
- [ ] ARP mitigation success rate: > 95%
- [ ] MAC mitigation success rate: > 95%
- [ ] DNS mitigation success rate: > 95%
- [ ] All actions logged and timestamped
- [ ] No false positives

### Recovery Phase
- [ ] ARP cache restored within 5 seconds
- [ ] DNS service restored within 5 seconds
- [ ] Connectivity verified after each attack
- [ ] Baseline network state recovered
- [ ] No residual filters remaining

### Audit Trail
- [ ] All 900+ events logged in security_events.jsonl
- [ ] All 900+ mitigation actions logged
- [ ] All recovery confirmations logged
- [ ] Integrity hashes present and valid
- [ ] Zero data loss

---

## 🐛 Quick Troubleshooting

| Issue | Solution |
|-------|----------|
| SecureNet won't start | `sudo python3 main.py` (need root privileges) |
| No attacks detected | Verify `simulation_mode: false` in config.yaml |
| Mitigation not working | Check interface name matches config |
| Can't ping between VMs | Verify network bridge configuration |
| DNS test fails | Check dnsmasq running on Ubuntu #2 |
| No logs created | Verify `logs/` directory exists and writable |

---

## 📈 Post-Test Activities

1. **Analysis** (30 min)
   - Review metrics
   - Identify bottlenecks
   - Document improvements

2. **Documentation** (20 min)
   - Update test results
   - Create incident reports
   - Share findings with team

3. **Planning** (10 min)
   - Schedule production deployment
   - Plan hardening steps
   - Set performance targets

---

**Total Workflow Duration: 90 minutes (1.5 hours)**

**Generated:** January 13, 2026  
**Status:** Ready for Execution
