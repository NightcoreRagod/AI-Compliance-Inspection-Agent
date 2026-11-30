#AI Access Control System

account_active = True
permission_granted = True
pii_detected = False

if account_active and permission_granted and not pii_detected:
    print("Allow: access can proceed")
else:
    print("BLOCK: Security check failed")