"""python -m mcp_audit_proxy.checker でも実行できるようにする。"""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
