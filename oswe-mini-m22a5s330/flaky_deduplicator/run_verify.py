import sys
import os
proj_root = os.path.dirname(__file__)
src_dir = os.path.join(proj_root, 'src')
# Ensure both src and project root are on sys.path so imports succeed
sys.path.insert(0, src_dir)
sys.path.insert(0, proj_root)
import verify_fix
success = verify_fix.verify_determinism()
print('\nEXIT_CODE', 0 if success else 1)
sys.exit(0 if success else 1)
