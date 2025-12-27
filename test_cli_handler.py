import sys
sys.path.append('/Users/xingmo/workspace/py/my-os/meaningless-check-in/cli')

from commands import CommandHandler

handler = CommandHandler("http://localhost:8001")

print("Testing register command...")
try:
    handler.cmd_register("clitest2")
    print("Register successful!")
except Exception as e:
    print(f"Register failed: {e}")
    import traceback
    traceback.print_exc()
