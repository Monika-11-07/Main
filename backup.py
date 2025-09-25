import shutil
import os
from datetime import datetime

# Create backup with timestamp
backup_name = f"tamil_practice_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"

if os.path.exists('tamil_practice.db'):
    shutil.copy('tamil_practice.db', backup_name)
    print(f"✅ Backup created: {backup_name}")
    print(f"📁 Location: {os.path.abspath(backup_name)}")
    
    # Also create a simple named backup
    shutil.copy('tamil_practice.db', 'tamil_practice_backup_original.db')
    print("✅ Simple backup also created: tamil_practice_backup_original.db")
else:
    print("❌ Original database not found")