#!/bin/bash
# SecureNet Ubuntu VM Quick Setup Script
# Run this on Ubuntu #1 and #2 to automatically configure everything

set -e

echo "╔════════════════════════════════════════════════════════╗"
echo "║     SecureNet Ubuntu VM Automatic Setup Script       ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

# Determine which role this VM should have
echo "Select VM Role:"
echo "1) Ubuntu #1 - SecureNet Defender (runs SecureNet)"
echo "2) Ubuntu #2 - Target Monitor (provides targets)"
echo ""
read -p "Enter choice (1 or 2): " ROLE

if [ "$ROLE" == "1" ]; then
    ROLE_NAME="DEFENDER"
    IP_ADDRESS="192.168.1.100"
elif [ "$ROLE" == "2" ]; then
    ROLE_NAME="TARGET_MONITOR"
    IP_ADDRESS="192.168.1.101"
else
    echo "❌ Invalid choice"
    exit 1
fi

echo ""
echo "✓ Selected Role: $ROLE_NAME ($IP_ADDRESS)"
echo ""

# Step 1: Update system
echo "📦 Step 1/5: Updating system packages..."
sudo apt-get update > /dev/null 2>&1
sudo apt-get upgrade -y > /dev/null 2>&1
echo "✅ System updated"
echo ""

# Step 2: Install common dependencies
echo "📦 Step 2/5: Installing common dependencies..."
sudo apt-get install -y \
  python3 python3-pip python3-dev \
  git curl wget \
  libpcap-dev libpcap0.8 \
  net-tools ethtool tcpdump \
  iptables arp-scan \
  openssh-server > /dev/null 2>&1
echo "✅ Common dependencies installed"
echo ""

# Step 3: Role-specific setup
if [ "$ROLE" == "1" ]; then
    echo "📦 Step 3/5: Setting up DEFENDER (SecureNet)..."
    
    # Clone repo if not exists
    if [ ! -d "securenet" ]; then
        echo "  Cloning SecureNet repository..."
        git clone https://github.com/yourusername/securenet.git > /dev/null 2>&1
    fi
    
    cd securenet
    
    # Install Python dependencies
    echo "  Installing Python packages..."
    pip3 install -r requirements.txt > /dev/null 2>&1
    pip3 install -e . > /dev/null 2>&1
    
    # Set network permissions
    echo "  Configuring network permissions..."
    sudo setcap cap_net_raw=ep /usr/bin/python3
    
    # Create logs directory
    mkdir -p logs
    
    echo "✅ DEFENDER setup complete"
    echo ""
    echo "🎯 Next steps:"
    echo "   1. Review and edit: nano config.yaml"
    echo "   2. Set: simulation_mode: false"
    echo "   3. Set: default_interface: eth0"
    echo "   4. Start system: sudo python3 main.py"
    echo ""
    
elif [ "$ROLE" == "2" ]; then
    echo "📦 Step 3/5: Setting up TARGET_MONITOR..."
    
    # Install DNS service for legitimate traffic
    echo "  Installing DNS service..."
    sudo apt-get install -y dnsmasq bind9 > /dev/null 2>&1
    
    # Start services
    echo "  Starting DNS services..."
    sudo systemctl start dnsmasq > /dev/null 2>&1
    sudo systemctl enable dnsmasq > /dev/null 2>&1
    
    echo "✅ TARGET_MONITOR setup complete"
    echo ""
    echo "🎯 Next steps:"
    echo "   1. Monitor logs from Ubuntu #1"
    echo "   2. Verify DNS is running: netstat -tlnp | grep 53"
    echo "   3. Test with: nslookup google.com 8.8.8.8"
    echo ""
fi

# Step 4: Network configuration verification
echo "📦 Step 4/5: Verifying network configuration..."

INTERFACE=$(ip link show | grep "^[0-9]:" | grep -v lo | head -1 | awk '{print $2}' | cut -d: -f1)
CURRENT_IP=$(ip addr show $INTERFACE | grep "inet " | awk '{print $2}' | cut -d/ -f1)

echo "  Network Interface: $INTERFACE"
echo "  Current IP: $CURRENT_IP"
echo ""

# Verify connectivity
echo "  Testing connectivity to other VMs..."
echo -n "    192.168.1.100 (Ubuntu #1): "
ping -c 1 -W 1 192.168.1.100 > /dev/null 2>&1 && echo "✅" || echo "❌"

echo -n "    192.168.1.101 (Ubuntu #2): "
ping -c 1 -W 1 192.168.1.101 > /dev/null 2>&1 && echo "✅" || echo "❌"

echo -n "    192.168.1.200 (Kali): "
ping -c 1 -W 1 192.168.1.200 > /dev/null 2>&1 && echo "✅" || echo "❌"

echo "✅ Network verification complete"
echo ""

# Step 5: Setup monitoring tools
echo "📦 Step 5/5: Setting up monitoring tools..."

# Create monitoring script
cat > monitor.sh << 'MONITOR_EOF'
#!/bin/bash
# Real-time monitoring of SecureNet

clear
echo "🔍 SecureNet Monitoring Dashboard"
echo "Press Ctrl+C to exit"
echo ""

while true; do
    clear
    echo "╔════════════════════════════════════════════╗"
    echo "║  📊 SECURENET REAL-TIME METRICS            ║"
    echo "╚════════════════════════════════════════════╝"
    echo ""
    
    if [ -f "logs/security_events.jsonl" ]; then
        TOTAL=$(wc -l < logs/security_events.jsonl)
        ARP=$(grep -c 'arp_spoofing' logs/security_events.jsonl || echo 0)
        MAC=$(grep -c 'mac_flooding' logs/security_events.jsonl || echo 0)
        DNS=$(grep -c 'dns_spoofing' logs/security_events.jsonl || echo 0)
        
        echo "📈 Detection Statistics:"
        echo "   Total Events: $TOTAL"
        echo "   ARP Spoofing: $ARP"
        echo "   MAC Flooding: $MAC"
        echo "   DNS Spoofing: $DNS"
        echo ""
    fi
    
    if [ -f "logs/mitigation_actions.jsonl" ]; then
        MITIGATIONS=$(wc -l < logs/mitigation_actions.jsonl)
        echo "🛡️  Mitigation Statistics:"
        echo "   Total Actions: $MITIGATIONS"
        echo ""
    fi
    
    echo "🔍 Latest Event:"
    if [ -f "logs/security_events.jsonl" ]; then
        tail -1 logs/security_events.jsonl | python3 -m json.tool 2>/dev/null | head -15 || echo "   (no events yet)"
    fi
    
    echo ""
    echo "⏱️  Refreshing in 5 seconds... (Ctrl+C to stop)"
    sleep 5
done
MONITOR_EOF

chmod +x monitor.sh
echo "✅ Monitoring script created: monitor.sh"
echo ""

# Final summary
echo "╔════════════════════════════════════════════════════════╗"
echo "║              ✅ SETUP COMPLETE                        ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""
echo "📋 Setup Summary:"
echo "   Role: $ROLE_NAME"
echo "   IP Address: $CURRENT_IP"
echo "   Network Interface: $INTERFACE"
echo ""

if [ "$ROLE" == "1" ]; then
    echo "🚀 Ready to run SecureNet:"
    echo "   $ cd securenet"
    echo "   $ nano config.yaml          # Review settings"
    echo "   $ sudo python3 main.py      # Start system"
    echo ""
    echo "📊 Monitor in separate terminal:"
    echo "   $ tail -f securenet/logs/security_events.jsonl"
elif [ "$ROLE" == "2" ]; then
    echo "🚀 Ready to monitor and test:"
    echo "   $ ssh ubuntu@192.168.1.100  # Connect to Defender"
    echo "   $ tail -f logs/security_events.jsonl  # Watch events"
fi

echo ""
echo "📚 Documentation:"
echo "   View full workflow: WORKFLOW_VM_DEPLOYMENT.md"
echo "   Run demo script: python3 demo.py"
echo ""
