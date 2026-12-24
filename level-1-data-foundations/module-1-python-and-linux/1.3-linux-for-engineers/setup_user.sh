!/bin/bash
 
set -e
 
USERNAME="appuser"
GROUPNAME="appgroup"
FOLDER="/opt/appdata"
PERMISSIONS=750
 
echo "Starting User Setup..."
 
if ! getent group "$GROUPNAME" > /dev/null; then
  groupadd "$GROUPNAME"
  echo "Group $GROUPNAME created."
else
  echo "Group $GROUPNAME already exists."
fi
 
if ! id "$USERNAME" > /dev/null 2>&1; then
  useradd -m -g "$GROUPNAME" -s /bin/bash "$USERNAME"
  echo "User $USERNAME created."
else
  echo "User $USERNAME already exists."
fi
 
echo "Configuring Folder Permissions..."
 
mkdir -p "$FOLDER"
 
chown "$USERNAME:$GROUPNAME" "$FOLDER"
chmod "$PERMISSIONS" "$FOLDER"
 
echo "Folder: $FOLDER"
echo "Owner: $USERNAME:$GROUPNAME"
echo "Permission: $PERMISSIONS"
 
echo "Running health checks..."
 
if id "$USERNAME" > /dev/null 2>&1; then
  echo "[PASS] User Exists."
else
  echo "[FAIL] User does not exist."
  exit 1
fi
 
if [ -d "$FOLDER" ]; then
  echo "[PASS] Folder Exists."
else
  echo "[FAIL] Folder does not exist."
  exit 1
fi
 
OWNER=$(stat -c "%U:%G" "$FOLDER")
 
if [ "$OWNER" == "$USERNAME:$GROUPNAME" ]; then
  echo "[PASS] Folder Ownership is correct."
else
  echo "[FAIL] Incorrect Folder Ownership."
  exit 1
fi
 
ACTUAL_PERMISSIONS=$(stat -c "%a" "$FOLDER")
 
if [ "$ACTUAL_PERMISSIONS" == "$PERMISSIONS" ]; then
  echo "[PASS] Folder Permissions are Correct."
else
  echo "[FAIL] Incorrect folder permissions."
  exit 1
fi
 
DISK_USAGE=$(df - h "$FOLDER" | awk 'NR==2 {print $5}')
 
echo "[INFO] Disk Usage: $DISK_USAGE"
 
echo "==================================="
echo "Setup and health checks completed!"
echo "==================================="
