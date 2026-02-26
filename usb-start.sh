#!/bin/bash

# colors for pretty output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${YELLOW}🚀 MedDeckAI: Starting USB Development Mode...${NC}"

# 1. Kill Zombie Emulators (Surgical cleanup)
echo -e "${YELLOW}🧹 Cleaning up zombie processes...${NC}"
# We redirect output to /dev/null to hide the aggressive "Killed" messages
pkill -9 -f qemu-system-x86_64 > /dev/null 2>&1 || true
pkill -9 -f "emulator -avd" > /dev/null 2>&1 || true

# 2. Reset ADB
echo -e "${YELLOW}🔄 Resetting ADB Server...${NC}"
adb kill-server
adb start-server > /dev/null 2>&1

# 3. Wait for USB Device
echo -e "${YELLOW}🔌 Waiting for physical USB device...${NC}"
echo "(Please ensure your phone is connected and USB Debugging is ON)"

# We wait specifically for a USB device (-d)
adb -d wait-for-device

# Get the device name
DEVICE_NAME=$(adb -d get-serialno)
echo -e "${GREEN}✅ Connected to device: $DEVICE_NAME${NC}"

# 4. Setup Port Forwarding (The Magic Fix)
echo -e "${YELLOW}🔗 Setting up port tunnels...${NC}"
adb -s "$DEVICE_NAME" reverse tcp:8000 tcp:8000
adb -s "$DEVICE_NAME" reverse tcp:8081 tcp:8081

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Tunnels established (8000 <-> 8000, 8081 <-> 8081)${NC}"
else
    echo -e "${RED}❌ Failed to create tunnels. Is the cable loose?${NC}"
    exit 1
fi

# 5. Start Expo
echo -e "${GREEN}📱 Starting Expo in Localhost Mode...${NC}"
echo "---------------------------------------------------"
# Use --localhost to force usage of the tunnels we just made
npx expo start --dev-client --localhost
