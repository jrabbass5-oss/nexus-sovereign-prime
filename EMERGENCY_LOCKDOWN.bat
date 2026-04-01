@echo off
echo ============================================
echo   SOVEREIGN EMERGENCY LOCKDOWN PROTOCOL
echo   Date: 2026-04-01
echo   Response to: Night Attack KB5086672
echo ============================================
echo.

echo [1/8] KILLING SSH SERVER...
net stop sshd 2>nul
sc config sshd start= disabled
netsh advfirewall firewall add rule name="SOVEREIGN-BLOCK-SSH-IN" dir=in protocol=tcp localport=22 action=block
echo     SSH Server DISABLED + Firewall BLOCKED.
echo.

echo [2/8] RE-DISABLING UPDATE SERVICES (they reset to Manual)...
net stop wuauserv 2>nul
sc config wuauserv start= disabled
net stop WaaSMedicSvc 2>nul
sc config WaaSMedicSvc start= disabled
net stop UsoSvc 2>nul
sc config UsoSvc start= disabled
net stop BITS 2>nul
sc config BITS start= disabled
echo     Windows Update infrastructure RE-DISABLED.
echo.

echo [3/8] DISABLING TELEMETRY SERVICES...
net stop DiagTrack 2>nul
sc config DiagTrack start= disabled
net stop dmwappushservice 2>nul
sc config dmwappushservice start= disabled
net stop WerSvc 2>nul
sc config WerSvc start= disabled
net stop CDPSvc 2>nul
sc config CDPSvc start= disabled
net stop WpnService 2>nul
sc config WpnService start= disabled
net stop DsSvc 2>nul
sc config DsSvc start= disabled
echo     Telemetry services NEUTRALIZED.
echo.

echo [4/8] BLOCKING EXPLORER OUTBOUND...
netsh advfirewall firewall add rule name="SOVEREIGN-BLOCK-EXPLORER" dir=out program="%WINDIR%\explorer.exe" action=block
echo     Explorer outbound BLOCKED.
echo.

echo [5/8] BLOCKING EDGE WEBVIEW2 OUTBOUND...
netsh advfirewall firewall add rule name="SOVEREIGN-BLOCK-WEBVIEW2-1" dir=out program="%PROGRAMFILES(x86)%\Microsoft\EdgeWebView\Application\msedgewebview2.exe" action=block
netsh advfirewall firewall add rule name="SOVEREIGN-BLOCK-WEBVIEW2-2" dir=out program="%LOCALAPPDATA%\Microsoft\EdgeWebView\Application\msedgewebview2.exe" action=block
echo     WebView2 BLOCKED.
echo.

echo [6/8] BLOCKING HP TELEMETRY...
netsh advfirewall firewall add rule name="SOVEREIGN-BLOCK-HP" dir=out program="%PROGRAMFILES%\HP\HP.HPX\HP.HPX.exe" action=block
echo     HP Telemetry BLOCKED.
echo.

echo [7/8] FORCING TELEMETRY REGISTRY...
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\DataCollection" /v AllowTelemetry /t REG_DWORD /d 0 /f
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\DataCollection" /v MaxTelemetryAllowed /t REG_DWORD /d 0 /f
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU" /v NoAutoUpdate /t REG_DWORD /d 1 /f
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU" /v AUOptions /t REG_DWORD /d 1 /f
echo     Registry HARDENED.
echo.

echo [8/8] VERIFYING...
echo --- SSH Port 22 ---
netstat -ano | findstr ":22 "
echo (If no output above, Port 22 is CLOSED)
echo.
echo --- Service States ---
sc query sshd | findstr STATE
sc query wuauserv | findstr STATE
sc query WaaSMedicSvc | findstr STATE
echo.

echo ============================================
echo   LOCKDOWN COMPLETE
echo   SSH: DEAD + FIREWALL BLOCKED
echo   Windows Update: RE-DISABLED
echo   WaaSMedicSvc: RE-DISABLED (the bypass agent)
echo   Explorer/WebView2/HP: BLOCKED
echo   Telemetry Registry: HARDENED
echo ============================================
echo.
echo NOTE: WaaSMedicSvc is Microsoft's "repair" service
echo that keeps re-enabling Windows Update. It was found
echo reset to MANUAL (from DISABLED) by tonight's update.
echo.
pause
