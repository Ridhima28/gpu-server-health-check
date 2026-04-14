
```bash
#!/bin/bash

echo "Setting up GPU Server Health Check Tool..."

# Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Clone Redfish Mockup Server if not already present
if [ ! -d "mockup_server/Redfish-Mockup-Server" ]; then
    echo "Cloning DMTF Redfish Mockup Server..."
    mkdir -p mockup_server
    cd mockup_server
    git clone https://github.com/DMTF/Redfish-Mockup-Server.git
    cd ..
else
    echo "Redfish Mockup Server already exists."
fi

# Make scripts executable
chmod +x scripts/run_health_check.sh

echo "Setup complete!"
echo ""
echo "To start the mock BMC server (in a new terminal):"
echo "  cd mockup_server/Redfish-Mockup-Server"
echo "  python3 mockup_server.py --mockup public-rackmount1"
echo ""
echo "To run the health check:"
echo "  source venv/bin/activate"
echo "  python3 src/fleet_health.py"