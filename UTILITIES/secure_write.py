# ==============================================================================
# 🛡️ SECURE WRITE FUNCTION (Sentinel Sigma v22 Hardening)
# ==============================================================================

def secure_write_file(path, content, logger=None):
    """
    SECURITY-HARDENED file write function.
    Only allows writes to SOVEREIGN_CORE_DIR or designated workspaces.
    
    Args:
        path: Relative or absolute file path
        content: File content to write
        logger: Optional logger instance
    
    Returns:
        tuple: (success: bool, message: str, actual_path: str)
    """
    import os
    
    # Allowed write zones
    # H:\ air-gap laptop offline (being replaced) — added local C:\ paths
    ALLOWED_ZONES = [
        r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME",
        r"C:\NEXUS_WORKSPACE",
        r"H:\Rabbass_Bridge\NEXUS_SOVEREIGN_PRIME",  # Restored when new laptop arrives
        r"H:\NEXUS_WORKSPACE",
    ]
    
    try:
        # Determine target path
        if os.path.isabs(path):
            target_path = os.path.abspath(path)
        else:
            # Relative paths default to SOVEREIGN_CORE_DIR
            target_path = os.path.abspath(os.path.join(ALLOWED_ZONES[0], path))
        
        # SECURITY CHECK: Verify path is in allowed zone
        path_authorized = False
        for zone in ALLOWED_ZONES:
            zone_abs = os.path.abspath(zone)
            if target_path.startswith(zone_abs):
                path_authorized = True
                break
        
        if not path_authorized:
            error_msg = f"SECURITY VIOLATION: Write to '{target_path}' BLOCKED (outside authorized zones)"
            if logger:
                logger.error(error_msg)
            return False, error_msg, target_path
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        
        # Write file
        with open(target_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Verify write (Reality Check)
        if os.path.exists(target_path):
            success_msg = f"File written successfully: {target_path}"
            if logger:
                logger.info(f"💾 MANIFESTED: {os.path.basename(target_path)}")
            return True, success_msg, target_path
        else:
            error_msg = "Write reported success but file not found (Reality Check FAILED)"
            if logger:
                logger.error(error_msg)
            return False, error_msg, target_path
    
    except Exception as e:
        error_msg = f"File write error: {str(e)}"
        if logger:
            logger.error(error_msg)
        return False, error_msg, path
