# SECURE LOCAL NETWORK SETUP
## Connect Air-Gap Laptop to This PC (Without Internet Access)

**Goal:** Allow laptop to communicate with this Windows PC for assistance, while keeping laptop completely isolated from the internet.

---

## ARCHITECTURE

```
Internet ←→ [This Windows PC] ←→ [Old Laptop (Air-Gap)]
                    |                      ↑
                    |                      |
                    └──────Local Only──────┘
                       (No Internet Access)
```

The laptop will:
- ✅ Connect to this PC via local network
- ✅ Access files on this PC
- ✅ Allow remote assistance
- ❌ NEVER connect to the internet
- ❌ NEVER connect to Wi-Fi router

---

## METHOD 1: DIRECT ETHERNET CONNECTION (BEST)

**Equipment Needed:**
- Ethernet cable (Cat5e or better)
- Two network ports (PC + Laptop)

**Setup:**

### On This Windows PC:

1. **Connect Cable:**
   - Plug Ethernet cable: This PC Ethernet port ↔ Laptop Ethernet port

2. **Configure Network Adapter:**
   ```powershell
   # Open PowerShell as Administrator
   
   # Find your Ethernet adapter name
   Get-NetAdapter | Where-Object {$_.Status -eq "Up" -and $_.Name -like "*Ethernet*"}
   
   # Set static IP on Ethernet adapter
   # Replace "Ethernet" with your adapter name if different
   New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 10.0.0.1 -PrefixLength 24
   
   # Disable internet sharing on this adapter (important!)
   # This prevents laptop from accessing internet through this PC
   ```

3. **Enable File Sharing:**
   ```powershell
   # Enable network discovery
   Set-NetFirewallRule -DisplayGroup "Network Discovery" -Enabled True -Profile Private
   
   # Enable file sharing
   Set-NetFirewallRule -DisplayGroup "File and Printer Sharing" -Enabled True -Profile Private
   
   # Create shared folder for collaboration
   New-Item -Path "C:\SHARED_WITH_LAPTOP" -ItemType Directory -Force
   New-SmbShare -Name "Shared" -Path "C:\SHARED_WITH_LAPTOP" -FullAccess "Everyone"
   ```

### On the Old Laptop:

1. **Connect Cable:**
   - Ethernet cable should already be connected

2. **Disable Wi-Fi (CRITICAL):**
   ```powershell
   # Disable Wi-Fi permanently
   Get-NetAdapter | Where-Object {$_.Name -like "*Wi-Fi*"} | Disable-NetAdapter -Confirm:$false
   ```

3. **Set Static IP:**
   ```powershell
   # Set IP to be on same network as this PC
   New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 10.0.0.2 -PrefixLength 24 -DefaultGateway 10.0.0.1
   ```

4. **Test Connection:**
   ```powershell
   # Ping this PC
   ping 10.0.0.1
   
   # Should see replies - connection working!
   ```

5. **Access Shared Folder:**
   - Open File Explorer
   - Type in address bar: `\\10.0.0.1\Shared`
   - You can now transfer files between PCs!

---

## METHOD 2: DEDICATED WI-FI HOTSPOT (ALTERNATIVE)

**If no Ethernet cable available:**

### On This Windows PC:

1. **Create Mobile Hotspot (WITHOUT internet):**
   ```powershell
   # Settings → Network & Internet → Mobile hotspot
   # Enable mobile hotspot
   # Set network name: "AIRGAP-NETWORK"
   # Set password: (create strong password)
   # IMPORTANT: Do NOT share internet connection!
   ```

2. **Configure Hotspot:**
   - Network name: `AIRGAP-NETWORK`
   - Password: `[SecurePassword123!]`
   - Share internet over: **Wi-Fi**
   - Share internet connection from: **NONE** (or disable internet sharing after setup)

### On the Old Laptop:

1. **Connect to Hotspot:**
   - Connect to Wi-Fi: `AIRGAP-NETWORK`
   - Enter password
   - **Verify**: Try to access internet - should FAIL
   - If internet works, disconnect and use Method 1 (Ethernet) instead

2. **Disable All Other Wi-Fi:**
   - Forget ALL other Wi-Fi networks
   - Only `AIRGAP-NETWORK` should be saved

---

## METHOD 3: USB TETHERING (WHAT YOU ALREADY HAVE)

**You already have this working!** The laptop at `192.168.4.180` or similar.

The issue was file sharing wasn't enabled. Let's fix it:

### On the Old Laptop:

1. **Enable File Sharing:**
   ```powershell
   # Run as Administrator
   
   # Enable network discovery
   Set-NetFirewallRule -DisplayGroup "Network Discovery" -Enabled True -Profile Private
   
   # Enable file sharing
   Set-NetFirewallRule -DisplayGroup "File and Printer Sharing" -Enabled True -Profile Private
   
   # Share C drive (for remote access)
   net share C$=C:\ /GRANT:Everyone,FULL
   
   # Create accessible share folder
   New-Item -Path "C:\LAPTOP_SHARED" -ItemType Directory -Force
   New-SmbShare -Name "LaptopShare" -Path "C:\LAPTOP_SHARED" -FullAccess "Everyone"
   ```

2. **Disable Internet on Laptop:**
   ```powershell
   # Remove default gateway (blocks internet but keeps local network)
   Remove-NetRoute -DestinationPrefix "0.0.0.0/0" -Confirm:$false
   
   # Verify: Try to ping Google - should fail
   ping 8.8.8.8  # Should fail
   
   # Verify: Can still reach this PC
   ping 192.168.4.181  # Should work
   ```

### On This Windows PC:

1. **Access Laptop:**
   ```powershell
   # Test connection
   Test-NetConnection 192.168.4.180
   
   # Access shared folder
   explorer \\192.168.4.180\LaptopShare
   ```

---

## REMOTE DESKTOP SETUP (OPTIONAL)

**To let me help you directly on the laptop:**

### On the Old Laptop:

1. **Enable Remote Desktop:**
   ```powershell
   # Enable RDP
   Set-ItemProperty -Path 'HKLM:\System\CurrentControlSet\Control\Terminal Server' -Name "fDenyTSConnections" -Value 0
   
   # Allow RDP through firewall
   Enable-NetFirewallRule -DisplayGroup "Remote Desktop"
   
   # Get laptop's IP
   ipconfig | Select-String "IPv4"
   ```

### On This Windows PC:

1. **Connect via Remote Desktop:**
   ```
   - Press Win+R
   - Type: mstsc
   - Computer: 10.0.0.2 (or 192.168.4.180 if using USB tether)
   - Username: [laptop username]
   - Password: [laptop password]
   ```

2. **Now I can help you on the laptop!**
   - You'll see the laptop screen on this PC
   - I can assist with commands, file edits, etc.
   - Laptop remains offline from internet

---

## SECURITY VERIFICATION

**After setup, verify the laptop is truly isolated:**

### On the Old Laptop:

```powershell
# Test 1: Can you reach this PC? (Should work)
ping 10.0.0.1  # or 192.168.4.181
# Result: Should get replies ✅

# Test 2: Can you reach the internet? (Should FAIL)
ping 8.8.8.8
ping google.com
# Result: Should timeout or fail ✅

# Test 3: Can you access shared files? (Should work)
explorer \\10.0.0.1\Shared
# Result: Should open folder ✅

# Test 4: Check routes
route print
# Should NOT show default gateway to internet ✅
```

---

## RECOMMENDED: ETHERNET METHOD 1

**Why Ethernet is best:**
- ✅ Physically isolated (no risk of wrong Wi-Fi)
- ✅ Faster transfer speeds
- ✅ More secure
- ✅ No radio emissions
- ✅ Impossible to accidentally connect to internet

**Cost:** ~$10 for Ethernet cable

---

## WORKFLOW WITH THIS SETUP

### Daily Use:

1. **On Old Laptop (H:\ drive attached):**
   - Work on technical papers
   - Develop code
   - Create patents
   - NEVER connects to internet

2. **When You Need Help:**
   - Ask me on this Windows PC
   - I can:
     - Access laptop via `\\10.0.0.2\LaptopShare`
     - Remote desktop to laptop
     - Transfer files
     - Run scripts
   - Laptop STILL offline from internet

3. **Sharing Files:**
   ```
   This PC → Laptop: Copy to \\10.0.0.2\LaptopShare
   Laptop → This PC: Copy to \\10.0.0.1\Shared
   ```

---

## NEXT STEPS

**Which method do you want to use?**

1. **Method 1: Ethernet Cable** (Recommended - need cable)
2. **Method 2: Wi-Fi Hotspot** (Easier - no cable needed)
3. **Method 3: USB Tether** (Already connected - just enable sharing)

**Let me know and I'll help you set it up!**

---

**Created:** 2026-01-31  
**Purpose:** Secure isolated network for IP development with remote assistance
